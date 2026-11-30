"""Capa de acceso a datos (repositories).

Es la ÚNICA capa que conoce la base de datos: arma las consultas (select),
agrega, borra y confirma los cambios (commit). Cada repository recibe la
sesión al crearse; los services solo llaman a sus métodos.
"""
