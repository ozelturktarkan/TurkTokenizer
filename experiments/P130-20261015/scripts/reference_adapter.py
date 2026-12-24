import torch
import torch.nn as nn
import torch.nn.functional as F

class P130SanitizedFeatureAdapter(nn.Module):
    def __init__(self, hidden_dim=1024, rank=32, num_features=24, num_relations=7):
        super().__init__()
        self.d = hidden_dim
        self.r = rank
        self.num_relations = num_relations
        
        # Projeksiyon matrisleri (FP32 korumalı)
        self.D = nn.Linear(hidden_dim, rank, bias=False)
        self.Up_m = nn.Linear(rank, hidden_dim, bias=False)
        self.Up_g = nn.Linear(rank, hidden_dim, bias=False)
        
        # Aday bazında doğrusal olmayan (sıra duyarsız) kodlayıcı katmanı
        self.Candidate_NonLinear = nn.Linear(rank, rank)
        
        # Sözcük ve kanal bazlı kapılar
        self.Gate_m = nn.Linear(rank, 1)
        self.Gate_g = nn.Linear(rank, 1)
        
        # Öğrenilebilir Tablolar
        self.H = nn.Embedding(num_features, rank)
        self.R = nn.Embedding(num_relations, rank)
        
        # Kesin sıfır başlatma: Plain checkpoint ileri hesap determinizmi güvencesi
        nn.init.zeros_(self.Up_m.weight)
        nn.init.zeros_(self.Up_g.weight)
        nn.init.zeros_(self.Gate_m.weight)
        nn.init.zeros_(self.Gate_g.weight)
        
        self.rho = 0.1
        self.epsilon = 1e-6

    def forward(self, e_t, word_ids, features_matrix, candidate_scores, candidate_mask, edges):
        """
        e_t: [B, T, 1024] (BF16/FP16 Giriş)
        word_ids: [B, T]
        features_matrix: [B, W, N, L] (int64)
        candidate_scores: [B, W, N] (Ham Skorlar - Girişte denetlenecektir)
        candidate_mask: [B, W, N] (bool)
        edges: [B, E, 3]
        """
        B, T, _ = e_t.shape
        device = e_t.device
        
        # 1. Giriş ve Geçerli Skor Sonluluk Denetimi (NaN/Inf Reddi Sözleşmesi)
        scores_f32 = candidate_scores.float()
        if not torch.isfinite(scores_f32).all():
            raise ValueError("candidate_scores tensoru NaN veya sonsuz (Inf) değerler içeriyor; veri sözleşmesi ihlal edildi.")
        
        # Harici amp sızıntılarını kesmek için yerel otomatik hassasiyet seçimi kapatılır
        with torch.amp.autocast(device_type=device.type, enabled=False):
            
            e_t_f32 = e_t.float()
            
            max_word_idx = word_ids.max().item()
            if max_word_idx < 0:
                return e_t
                
            # Sözcük sayaçları ve norm hesapları
            word_counts = torch.zeros((B, max_word_idx + 1), device=device, dtype=torch.float32)
            u_w = torch.zeros((B, max_word_idx + 1, self.d), device=device, dtype=torch.float32)
            s_w_sq = torch.zeros((B, max_word_idx + 1), device=device, dtype=torch.float32)
            
            for b in range(B):
                for t in range(T):
                    w = word_ids[b, t].item()
                    if w >= 0:
                        u_w[b, w] += e_t_f32[b, t]
                        s_w_sq[b, w] += torch.sum(e_t_f32[b, t] ** 2)
                        word_counts[b, w] += 1.0
                        
            # Sıfır sayım bölme koruması (.clamp_min ile güvenli payda)
            safe_counts = word_counts.clamp_min(1.0)
            u_w = torch.where((word_counts > 0).unsqueeze(-1), u_w / safe_counts.unsqueeze(-1), u_w)
            s_w = torch.where(word_counts > 0, torch.sqrt(s_w_sq / safe_counts), torch.zeros_like(s_w_sq))
            
            z_w = self.D(F.layer_norm(u_w, (self.d,)))

            # Aday Bazında Doğrusal Olmayan Kodlama Kanalı (f_w)
            _, W_len, N_cand, L_feat = features_matrix.shape
            f_w = torch.zeros((B, max_word_idx + 1, self.r), device=device, dtype=torch.float32)
            
            # Maske taşmasını önlemek adına sonlu en küçük negatif büyüklük enjekte edilir
            inf_mask = torch.full_like(scores_f32, -torch.finfo(torch.float32).max)
            sanitized_scores = torch.where(candidate_mask, scores_f32, inf_mask)
            candidate_probs = F.softmax(sanitized_scores, dim=-1)
            
            for b in range(B):
                for w in range(min(max_word_idx + 1, W_len)):
                    # Tüm adaylar maskeliyse (Aday-Yok) uniform hesap yerine sıfırla
                    if word_counts[b, w] == 0 or not candidate_mask[b, w].any():
                        continue
                        
                    cand_vectors = torch.zeros((N_cand, self.r), device=device, dtype=torch.float32)
                    for n in range(N_cand):
                        if candidate_mask[b, w, n]:
                            f_ids = features_matrix[b, w, n][features_matrix[b, w, n] > 0]
                            if len(f_ids) > 0:
                                # Sıra duyarsız, aday bazında doğrusal olmayan kodlama
                                raw_mean = torch.mean(self.H(f_ids), dim=0)
                                cand_vectors[n] = F.gelu(self.Candidate_NonLinear(raw_mean))
                    
                    f_w[b, w] = torch.sum(cand_vectors * candidate_probs[b, w].unsqueeze(-1), dim=0)

            # Örneğe Özgü ve Sınır Denetimli İlişki Kanalı (g_w)
            g_w = torch.zeros((B, max_word_idx + 1, self.r), device=device, dtype=torch.float32)
            in_degrees = torch.zeros((B, max_word_idx + 1), device=device, dtype=torch.float32)
            
            for b in range(B):
                for edge in edges[b]:
                    # B Çözümü: edge.item() scalar dönüşüm hatası giderildi, indeksler açıkça atandı
                    src = edge[0].item()
                    dst = edge[1].item()
                    rel = edge[2].item()
                    
                    # İlişki ID üst sınır kontrolü ve örneğe özgü kenar maskesi
                    if rel > 0 and rel < self.num_relations:
                        if src >= 0 and dst >= 0 and src <= max_word_idx and dst <= max_word_idx:
                            # Kenara ait sözcükler bu batch satırında gerçekten var mı?
                            if word_counts[b, src] > 0 and word_counts[b, dst] > 0:
                                m_edge = torch.tanh(z_w[b, src] + self.R(torch.tensor(rel, device=device)))
                                g_w[b, dst] += m_edge
                                in_degrees[b, dst] += 1.0
                                
                for w in range(max_word_idx + 1):
                    if in_degrees[b, w] > 0:
                        g_w[b, w] = g_w[b, w] / torch.sqrt(in_degrees[b, w])

            # Kanal Kapılama ve Yüksek Uzay Birleşimi
            gate_m = torch.sigmoid(self.Gate_m(f_w))
            gate_g = torch.sigmoid(self.Gate_g(g_w))
            
            v_w_high = (self.Up_m(f_w) * gate_m) + (self.Up_g(g_w) * gate_g)
            
            # Pratik Düzenleyici Sözleşmesi (Pragmatic Regulator)
            # Cast öncesi yüksek boyutlu düzeltme matematiksel olarak rho*s_w ile sınırlanır
            v_w_high_norm = torch.norm(v_w_high, p=2, dim=-1)
            c_w = torch.min(torch.ones_like(v_w_high_norm), (self.rho * s_w) / (v_w_high_norm + self.epsilon))
            
            delta_w_high = c_w.unsqueeze(-1) * v_w_high

            # Geri Dağıtım (Parça Karekök Ölçeklemesi)
            e_t_updated = e_t_f32.clone()
            for b in range(B):
                for t in range(T):
                    w = word_ids[b, t].item()
                    if w >= 0 and w <= max_word_idx and word_counts[b, w] > 0:
                        e_t_updated[b, t] += delta_w_high[b, w] / torch.sqrt(word_counts[b, w])
                            
            # Nihai BF16 cast farkı, açıkça tanımlanmış sayısal toleransla kabul edilir
            output_tensor = e_t_updated.to(e_t.dtype)
            
        return output_tensor