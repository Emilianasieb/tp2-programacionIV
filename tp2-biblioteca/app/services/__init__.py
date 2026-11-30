"""Capa de lógica de negocio (services).

Los services no saben dónde está la base de datos: no importan la sesión
ni hacen consultas. Reciben los repositories que necesitan al crearse
(ver app/dependencies.py) y les piden los datos.
"""
