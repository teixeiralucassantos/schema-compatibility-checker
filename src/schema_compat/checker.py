from dataclasses import dataclass, field
from typing import Any, List, Optional


@dataclass(frozen=True)
class FieldSchema:
    name: str
    type_name: str
    required: bool = True
    default: Any = None


@dataclass
class CompatibilityResult:
    violations: List[str] = field(default_factory=list)

    @property
    def is_compatible(self) -> bool:
        return not self.violations


def check_backward_compatibility(old_fields: List[FieldSchema], new_fields: List[FieldSchema]) -> CompatibilityResult:
    """Verifica se um NOVO schema e compativel para tras com um schema
    ANTIGO -- ou seja, se um leitor usando o novo schema consegue
    processar corretamente dados que foram escritos usando o schema
    antigo. Este e o tipo de verificacao feito por um schema registry
    (ex: Confluent Schema Registry para Avro/Protobuf) antes de permitir
    que uma nova versao de schema seja publicada em um topico de
    mensageria ja em producao.

    Regras de compatibilidade para tras:
    - Um campo REMOVIDO no novo schema e seguro: dados antigos tem o
      campo, mas o leitor novo simplesmente o ignora.
    - Um campo ADICIONADO no novo schema PRECISA ter um valor padrao
      (default), porque dados escritos com o schema antigo nao tem esse
      campo -- sem um default, o leitor novo nao saberia que valor usar
      para esse campo ao ler um registro antigo.
    - Um campo que muda de TIPO e sempre incompativel: o leitor novo
      interpretaria os bytes do tipo antigo incorretamente.
    - Um campo que passa de opcional para OBRIGATORIO sem ter um
      default e incompativel, pelo mesmo motivo que um campo adicionado
      sem default.
    """
    result = CompatibilityResult()

    old_by_name = {f.name: f for f in old_fields}
    new_by_name = {f.name: f for f in new_fields}

    for name, new_field in new_by_name.items():
        old_field = old_by_name.get(name)

        if old_field is None:
            # campo novo: precisa de default, pois dados antigos nao o tem
            if new_field.required and new_field.default is None:
                result.violations.append(
                    f"campo novo '{name}' e obrigatorio e nao tem valor padrao: "
                    f"dados antigos nao tem este campo"
                )
            continue

        if old_field.type_name != new_field.type_name:
            result.violations.append(
                f"campo '{name}' mudou de tipo: '{old_field.type_name}' para '{new_field.type_name}'"
            )
            continue

        if not old_field.required and new_field.required and new_field.default is None:
            result.violations.append(
                f"campo '{name}' passou de opcional para obrigatorio sem valor padrao"
            )

    return result
