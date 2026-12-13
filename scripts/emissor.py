"""Emissor DEV do DM RFID Bridge 7.6 (nao testado em Windows).

A chave Ed25519 catalogo-7.6 e derivada do segredo do repositorio
(SHA-256 do valor) e so existe dentro da execucao do GitHub Actions.
"""
import base64
import hashlib
import json
import os
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ORIGEM = "https://796c713a-145d-48d5-82a4-9f6f998ed9f2-00-210ed870oljpj.janeway.replit.dev"
RECEITA = "47eebc254584acd18edf464614f328b648e07773e67ec56263f35d5ec7734cb9"
CARGA = "b5d2887384cf6394e991bf8f3967a70ded5dd9b4c8f200e101f4bb47112b0aee"


def chave():
    segredo = os.environ.get("SEGREDO", "").strip()
    if len(segredo) < 32:
        sys.exit("segredo CATALOGO_76_SEGREDO ausente ou curto demais")
    return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(segredo.encode()).digest())


def x_publico(k):
    return base64.urlsafe_b64encode(k.public_key().public_bytes_raw()).rstrip(b"=").decode()


def servicos():
    k = chave()
    doc = {
        "finalidade": "servicos-de-liberacao-do-bridge-dev",
        "versao": "7.6",
        "origem": ORIGEM,
        "receitaSha256": RECEITA,
        "cargaSha256": CARGA,
        "keys": [{
            "kty": "OKP", "crv": "Ed25519", "x": x_publico(k), "use": "sig",
            "alg": "EdDSA", "kid": "catalogo-7.6", "key_ops": ["verify"],
        }],
    }
    sys.stdout.write(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def assinar(saida):
    dados = base64.b64decode(os.environ["CATALOGO_B64"], validate=True)
    if hashlib.sha256(dados).hexdigest() != os.environ["ESPERADO"].strip().lower():
        sys.exit("SHA-256 do catalogo nao confere")
    json.loads(dados)
    k = chave()
    sig = k.sign(dados)
    k.public_key().verify(sig, dados)
    assert len(sig) == 64
    with open(os.path.join(saida, "catalogo.json"), "wb") as f:
        f.write(dados)
    with open(os.path.join(saida, "catalogo.sig"), "wb") as f:
        f.write(sig)
    print("x catalogo-7.6:", x_publico(k))


DOMINIO_BANCADA = b"dm-bridge-7.6/confirmacao-presencial/bancada\n"


def assinar_bancada(saida):
    """Assina bancada.json (primeiro ensaio presencial, sem RF) com o dominio
    dm-bridge-7.6/confirmacao-presencial/bancada + LF + bytes exatos."""
    from datetime import datetime
    dados = base64.b64decode(os.environ["BANCADA_B64"], validate=True)
    if hashlib.sha256(dados).hexdigest() != os.environ["ESPERADO"].strip().lower():
        sys.exit("SHA-256 da autorizacao de bancada nao confere")
    a = json.loads(dados)
    campos = {"uso", "origem", "sha256", "manifestoSha256", "commit", "masterId",
              "validaDesde", "validaAte", "primeiroUso"}
    if set(a) != campos or a["uso"] != "primeiro-ensaio-privado-sem-rf-7.6" or a["origem"] != ORIGEM:
        sys.exit("autorizacao de bancada fora do formato esperado")
    if set(a["primeiroUso"]) != {"modo", "autorizacaoId"} or \
            a["primeiroUso"]["modo"] != "confirmar-um-computador-presencialmente":
        sys.exit("primeiroUso fora do formato esperado")
    ini = datetime.fromisoformat(a["validaDesde"].replace("Z", "+00:00"))
    fim = datetime.fromisoformat(a["validaAte"].replace("Z", "+00:00"))
    if not (0 < (fim - ini).total_seconds() <= 86400):
        sys.exit("janela da autorizacao deve ter no maximo 24 horas")
    k = chave()
    msg = DOMINIO_BANCADA + dados
    sig = k.sign(msg)
    k.public_key().verify(sig, msg)
    assert len(sig) == 64
    with open(os.path.join(saida, "bancada.json"), "wb") as f:
        f.write(dados)
    with open(os.path.join(saida, "bancada.sig"), "wb") as f:
        f.write(sig)
    print("x catalogo-7.6:", x_publico(k))


if __name__ == "__main__":
    if sys.argv[1:] == ["servicos"]:
        servicos()
    elif len(sys.argv) == 3 and sys.argv[1] == "assinar":
        assinar(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "assinar-bancada":
        assinar_bancada(sys.argv[2])
    else:
        sys.exit("uso: emissor.py servicos | assinar DIR | assinar-bancada DIR")
