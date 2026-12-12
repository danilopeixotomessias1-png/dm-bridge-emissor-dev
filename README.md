# Emissor do DM RFID Bridge 7.6 DEV

Edição DEV, não testada em Windows.

- `servicos-publicos.json`: identifica a chave pública `catalogo-7.6` e autoriza os SHA-256 da receita e da carga para o DM DEV.
- `emitir-servicos.yml`: atesta os bytes de `servicos-publicos.json` pelo GitHub Actions e publica o atestado e as raízes de confiança.
- `assinar-catalogo.yml`: assina `catalogo.json` com a chave privada guardada só nos segredos deste repositório.

A chave privada não fica em nenhum arquivo.
