from odoo import api, fields, models


class AgobrasRubro(models.Model):
    _name = "agobras.rubro"
    _description = "Rubro de obra"
    _sql_constraints = [
        ("agobras_rubro_code_unique", "unique(code)", "El código debe ser único."),
    ]

    code = fields.Integer(index=True)
    name = fields.Char(required=True)
    description = fields.Text()
    active = fields.Boolean(default=True)

