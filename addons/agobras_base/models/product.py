from odoo import api, fields, models


class AgobrasProduct(models.Model):
    _name = "agobras.product"
    _description = "Producto/Servicio de obra (Origen: hoja 'lista despl')"
    _rec_name = "name"

    x_code = fields.Char(string="Código", required=True, index=True)
    name = fields.Char(required=True)
    uom_id = fields.Many2one("uom.uom", string="Unidad", required=True)

    product_type = fields.Selection(
        [
            ("material", "Material"),
            ("mano_obra", "Mano de obra"),
            ("servicio", "Servicio"),
        ],
        required=True,
        default="material",
    )

    category_id = fields.Many2one("agobras.rubro", string="Rubro")

    purchase_type = fields.Selection(
        [
            ("compra_directa", "Compra directa"),
            ("acopio", "Acopio"),
            ("stock", "Stock"),
        ],
        string="Tipo de compra",
        default="compra_directa",
    )

    cac_applies = fields.Boolean(string="Ajusta por CAC", default=False)
    cac_last_update = fields.Date(string="Último ajuste CAC")

    currency_id = fields.Many2one(
        "res.currency",
        string="Moneda",
        default=lambda self: self.env.company.currency_id.id,
    )

    price_history_ids = fields.One2many(
        "agobras.product.price", "product_id", string="Historial de precios"
    )

    # Campo flexible para datos de origen no mapeados del Excel
    x_extra = fields.Json(string="Datos extra")

    _sql_constraints = [
        ("agobras_product_x_code_uniq", "unique(x_code)", "El código debe ser único."),
    ]

