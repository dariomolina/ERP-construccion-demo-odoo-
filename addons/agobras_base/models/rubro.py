from odoo import api, fields, models


class AgobrasRubro(models.Model):
    _name = "agobras.rubro"
    _description = "Rubro de obra (Origen: hoja 'lista despl')"

    name = fields.Char(required=True)
    code = fields.Char(index=True)
    description = fields.Text()
    parent_id = fields.Many2one("agobras.rubro", string="Rubro padre", index=True)
    child_ids = fields.One2many("agobras.rubro", "parent_id", string="Subrubros")
    active = fields.Boolean(default=True)

