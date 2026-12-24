"""Read-only package and input validation. No model construction or experiment."""
from .material import panel, validate, verify_inputs


def preflight():
    verify_inputs()
    items = panel()
    sizes = validate(items)
    print(f"P250 hazırlığı doğrulandı. {len(items)} farklı metin, 23.478 DEV sözcüğü, "
          f"{sum(sizes.values())} arşiv ve taslak denetimi. Modeller yüklenmedi.")
