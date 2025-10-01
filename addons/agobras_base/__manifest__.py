{
    "name": "AgObras Base",
    "summary": "Catálogo de obras: productos, rubros y precios históricos",
    "version": "18.0.1.0.0",
    "author": "AgObras",
    "website": "https://example.com",
    "license": "LGPL-3",
    "category": "Project/Construction",
    "depends": [
        "base",
        "product",
        "uom",
        "contacts"
    ],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/rubros.xml",
        "views/menu.xml",
        "views/rubro_views.xml",
        "views/product_views.xml"
    ],
    "demo": [
        "data/demo_rubros.xml",
        "data/demo_products.xml"
    ],
    "application": True,
}

