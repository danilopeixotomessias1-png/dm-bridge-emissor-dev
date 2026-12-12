# Emissor do DM RFID Bridge 7.6 DEV

Edição DEV, não testada em Windows.

- `scripts/emissor.py`: gera `servicos-publicos.json` (chave pública `catalogo-7.6`, SHA-256 da receita e da carga, origem do DM DEV) e assina `catalogo.json`.
- `emitir-servicos.yml`: atesta os bytes de `servicos-publicos.json` pelo GitHub Actions e publica o atestado e as raízes de confiança.
- `assinar-catalogo.yml`: assina `catalogo.json` com a chave privada guardada só nos segredos deste repositório.

A chave privada é derivada do segredo `CATALOGO_76_SEGREDO` e só existe dentro da execução do GitHub Actions; não fica em nenhum arquivo.
