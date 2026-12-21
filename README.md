# SG-CICT — Sistema de Gestión del Centro de Instrumentación Científico-Técnica (UCO)

Aplicación en Python desarrollada para la práctica final de Ingeniería del Software (P3 + P4) que centraliza la reserva de instrumentos científicos, la gestión de incidencias/averías (`CU-05`), el control de usuarios y la facturación mensual (`CU-10`).

## Requisitos previos

- Python 3.12+ (solo utiliza librerías estándar, no requiere instalar paquetes externos con `pip`).

## Estructura del proyecto

- `main.py`: Punto de entrada en consola y carga de datos iniciales de prueba.
- `web_ui.py`: Interfaz web local (`http://localhost:8000`) con login de sesión única (`RNF-04`), catálogo de equipos, formulario de nuevas reservas (`New Booking`), reporte de averías (`CU-05`), facturación mensual (`CU-10`) y privacidad/soporte (`RNF-01`, `RNF-05`).
- `CONTRATO.md`: Especificación común de clases, atributos y métodos acordada por el equipo.
- `src/models/`: Clases del dominio (Factura, modelos de usuarios, instrumentos y reservas).
- `src/services/`: Lógica de negocio por módulos (autenticación, catálogo, reservas, averías y facturación).
- `src/ui/`: Interfaz de consola íntegramente en inglés (`RNF-02`) con control de sesión única (`RNF-04`).
- `src/persistence/`: Capa de acceso y persistencia de datos.
- `tests/integration/`: Pruebas automáticas de integración (`unittest`).
- `data/diagramas/`: Diagramas UML de diseño (Actividad, Paquetes/Componentes y Despliegue).
- `docs/`: Documentación entregable (`Memoria_Tecnica_SG-CICT.pdf` y `Manual_de_Usuario_SG-CICT.pdf`).

## Vídeo de demostración

Puedes ver o descargar la demostración funcional de la aplicación y la ejecución de los tests aquí:

- [Demo_SG-CICT.mp4](docs/Demo_SG-CICT)

## Cómo ejecutar la aplicación

Desde la raíz del repositorio (`SG-CICT`):

**Interfaz web:**

```bash
python3 web_ui.py
```
