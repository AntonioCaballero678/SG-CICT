# SG-CICT — Sistema de Gestión de Reservas y Equipamiento

Aplicación en Python para la gestión de usuarios, laboratorios e instrumentos científicos del SG-CICT. Esta rama (`gestion-usuarios`) implementa los modelos de dominio principales y sus pruebas unitarias.

## Estructura del proyecto

```text
SG-CICT/
├── src/
│   ├── equipment/
│   │   ├── __init__.py
│   │   └── equipment.py      # Clases EstadoInstrumento, Instrumento y Laboratorio
│   ├── users/
│   │   ├── __init__.py
│   │   └── users.py          # Clases TipoInvestigador, Usuario y roles derivados
│   ├── models/
│   ├── persistence/
│   ├── services/
│   └── ui/
├── tests/
│   ├── integration/
│   └── unit/
│       ├── test_usuarios_y_equipos.py
│       └── test_averias_y_facturacion.py
├── CONTRATO.md
├── main.py
└── README.md
```
