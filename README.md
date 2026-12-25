# Schema Compatibility Checker

Verifica se uma nova versao de schema e compativel para tras com a
versao anterior — se um leitor usando o novo schema consegue processar
corretamente dados que foram escritos usando o schema antigo. O tipo de
verificacao feito por um schema registry (ex: Confluent Schema Registry
para Avro/Protobuf) antes de permitir que uma nova versao de schema
seja publicada em um topico de mensageria ja em producao.

## Funcionalidades

- `FieldSchema(name, type_name, required, default)`: descreve um campo
  de um schema.
- `check_backward_compatibility(old_fields, new_fields)`: compara as
  duas versoes e retorna um `CompatibilityResult` com todas as
  violacoes encontradas (campo novo obrigatorio sem default, mudanca de
  tipo, campo que passou de opcional para obrigatorio sem default).

## Problema resolvido

Evoluir o schema de um formato de dados usado em producao (mensagens
Kafka, eventos, APIs versionadas) sem quebrar consumidores que ainda
nao foram atualizados e um dos problemas mais delicados de sistemas
distribuidos. Publicar uma nova versao do schema que remove uma
validacao implicita, muda o tipo de um campo, ou adiciona um campo
obrigatorio sem valor padrao pode fazer com que leitores usando o novo
schema falhem ao processar dados escritos com o schema antigo (que
continuam existindo em filas, logs e armazenamento ate muito depois do
deploy). Este verificador aplica as regras de compatibilidade para tras
automaticamente, ANTES da nova versao ser publicada, pegando a maioria
dos erros de evolucao de schema em tempo de revisao em vez de em
producao.

## Arquitetura

- `src/schema_compat/checker.py` —
  `check_backward_compatibility()`: compara os dois conjuntos de campos
  por nome; um campo so no schema novo precisa de `default` quando
  `required=True` (senao dados antigos nao tem como preenche-lo); um
  campo em comum com tipo diferente e sempre uma violacao; um campo que
  vira obrigatorio sem default tambem e.

## Instalacao

```powershell
pip install -r requirements.txt
```

## Uso

```python
from schema_compat.checker import FieldSchema, check_backward_compatibility

schema_antigo = [FieldSchema(name="id", type_name="string")]
schema_novo = [
    FieldSchema(name="id", type_name="string"),
    FieldSchema(name="ativo", type_name="boolean", required=True, default=None),  # sem default!
]

resultado = check_backward_compatibility(schema_antigo, schema_novo)
if not resultado.is_compatible:
    for violacao in resultado.violations:
        print(f"ERRO: {violacao}")
    bloquear_publicacao_do_novo_schema()
```

## Testes

```powershell
pytest -v
```

11 testes cobrindo schemas identicos, remocao de campo (compativel),
adicao com e sem default, adicao de campo opcional sem default, mudanca
de tipo, mudanca de opcional para obrigatorio com e sem default,
multiplas violacoes no mesmo schema, schemas vazios e campo obrigatorio
permanecendo obrigatorio com mesmo tipo.

## Limitacoes conhecidas

- Nao verifica compatibilidade FORWARD (se um leitor com o schema
  ANTIGO consegue ler dados escritos com o schema NOVO), apenas
  backward.
- Tipos sao comparados por nome exato (string); nao modela
  compatibilidade de promocao numerica (ex: int para long), que alguns
  formatos como Avro permitem.

## Licenca

MIT
