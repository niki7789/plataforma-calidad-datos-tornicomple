"""RNF03: contraseñas con hash, token JWT y roles (las 8 pruebas del Spike 4 a nivel de función)."""
from datetime import datetime, timedelta, timezone
import pytest
from app.seguridad import hash_clave, verificar_clave, crear_token, verificar_token, ErrorAuth


def test_hash_no_guarda_texto_plano_y_verifica():
    h = hash_clave("ClavePrueba#2026")
    assert "ClavePrueba" not in h and verificar_clave("ClavePrueba#2026", h) and not verificar_clave("otra", h)


def test_hash_mal_formado_no_verifica():
    assert verificar_clave("x", "basura") is False


def test_token_valido_empleado():
    assert verificar_token(crear_token("e@x.test", "empleado"))["rol"] == "empleado"


@pytest.mark.parametrize("token,status", [(None, 401), ("abc.def.ghi", 401)])
def test_sin_token_o_alterado_401(token, status):
    with pytest.raises(ErrorAuth) as e: verificar_token(token)
    assert e.value.status == status


def test_token_vencido_401():
    t = crear_token("e@x.test", "empleado", datetime.now(timezone.utc) - timedelta(minutes=1))
    with pytest.raises(ErrorAuth) as e: verificar_token(t)
    assert e.value.status == 401


def test_token_con_firma_distinta_401():
    t = crear_token("e@x.test", "empleado")
    with pytest.raises(ErrorAuth) as e: verificar_token(t[:-3] + ("AAA" if t[-3:] != "AAA" else "BBB"))
    assert e.value.status == 401


def test_empleado_en_ruta_de_administrador_403():
    with pytest.raises(ErrorAuth) as e: verificar_token(crear_token("e@x.test", "empleado"), {"administrador"})
    assert e.value.status == 403


def test_administrador_en_ruta_de_administrador_200():
    assert verificar_token(crear_token("a@x.test", "administrador"), {"administrador"})["sub"] == "a@x.test"


def test_rol_invalido_no_genera_token():
    with pytest.raises(ValueError): crear_token("x@x.test", "visitante")
