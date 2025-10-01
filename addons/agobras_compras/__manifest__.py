{
    "name": "AgObras Compras",
    "summary": "Comparativa RFQ y vínculo de compras a presupuesto",
    "version": "18.0.1.0.0",
    "author": "AgObras",
    "license": "LGPL-3",
    "category": "Purchases/Construction",
    "depends": ["purchase", "stock", "agobras_presupuesto"],
    "data": [
        "security/ir.model.access.csv",
        "views/rfq_comparison_views.xml",
        "views/purchase_inherit_views.xml",
        "views/menu.xml"
    ],
    "application": True,
}

