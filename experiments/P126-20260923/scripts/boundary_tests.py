from common import *
from transformers import AutoTokenizer
import unicodedata
def main():
 tok=AutoTokenizer.from_pretrained(str(MODEL),local_files_only=True,trust_remote_code=False)
 value=boundary_id(tok);assert value!=tok.eos_token_id and tok.pad_token_id==value
 examples=['evlerimizden','🙂 İstanbul İ I ı i e\u0301','Bu benim evim.','a\n\nb\t c']
 for text in examples:
  e=tok(text,add_special_tokens=False,return_offsets_mapping=True);assert tok.decode(e['input_ids'],skip_special_tokens=False,clean_up_tokenization_spaces=False)==unicodedata.normalize('NFC',text)
  seq=[value]+e['input_ids']+[value];assert seq[0]==seq[-1]==151643
  assert len(seq)-1==len(e['input_ids'])+1
 write(BASE/'results/boundary-tests.json',dict(status='PASS',document_prefix_id=value,document_eos_id=value,pad_id=tok.pad_token_id,tokenizer_metadata_eos_id=tok.eos_token_id,tokenizer_metadata_eos_name=tok.eos_token,source='model config and generation config plus literal <|endoftext|> token ID; not tokenizer.eos_token_id',normalization='Original Qwen NFC normalizer kept. Arbitrary Unicode raw roundtrip not guaranteed; every actual selected train/eval text separately requires exact raw roundtrip.',examples=len(examples)))
if __name__=='__main__':main()
