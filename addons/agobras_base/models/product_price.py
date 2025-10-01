from odoo import api, fields, models


class AgobrasProductPrice(models.Model):
    _name = "agobras.product.price"
    _description = "Historial de precios por proveedor"
    _order = "date desc, id desc"

    product_id = fields.Many2one(
        "agobras.product", string="Producto", required=True, ondelete="cascade"
    )
    vendor_id = fields.Many2one(
        comodel_name="res.partner",
        string="Proveedor",
        domain=[("supplier_rank", ">", 0)],
    )
    price = fields.Monetary(required=True)
    currency_id = fields.Many2one(
        "res.currency", default=lambda self: self.env.company.currency_id.id
    )
    date = fields.Date(required=True)
    note = fields.Text()

