
# SG-CICT — Sistema de Gestión del Centro de Instrumentación Científico-Técnica (UCO)

Aplicación en Python desarrollada para la práctica final de Ingeniería del Software (P3 + P4) que centraliza la reserva de instrumentos científicos, la gestión de incidencias/averías, el control de usuarios y la facturación mensual.

## Requisitos previos

* **Python 3.12+** (solo utiliza librerías estándar, no requiere instalar paquetes externos con `pip`).

## Estructura del proyecto

* `main.py`: Punto de entrada del sistema y carga de datos iniciales de prueba.
* `CONTRATO.md`: Especificación común de clases, atributos y métodos acordada por el equipo.
* `src/models/`: Clases del dominio (`Factura`, modelos de usuarios, instrumentos y reservas).
* `src/services/`: Lógica de negocio por módulos (autenticación, catálogo, reservas, averías y facturación).
* `src/ui/`: Interfaz de consola íntegramente en inglés (`RNF-02`) con control de sesión única (`RNF-04`).
* `src/persistence/`: Capa de acceso y persistencia de datos.
* `tests/integration/`: Pruebas automáticas de integración (`unittest`).
* `data/diagramas/`: Diagramas UML de diseño (Actividad, Paquetes/Componentes y Despliegue).

## Cómo ejecutar la aplicación

En la raíz del repositorio (`SG-CICT`), ejecuta:

```bash
python3 main.py
```
