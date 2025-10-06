from odoo import api, fields, models


class AgobrasBudgetLine(models.Model):
    _name = "agobras.budget.line"
    _description = "Línea de Presupuesto (Origen: hoja 'presupuesto')"
    _order = "sequence, id"

    budget_id = fields.Many2one("agobras.budget", required=True, ondelete="cascade")
    rubro_id = fields.Many2one("agobras.rubro", string="Rubro")
    product_id = fields.Many2one("agobras.product", string="Producto")
    plant = fields.Char(string="Planta")
    item_code = fields.Char(index=True)
    description = fields.Text()
    unit = fields.Char()
    qty_estimated = fields.Float(default=0.0)

    unit_price_material = fields.Monetary()
    unit_price_labour = fields.Monetary()
    currency_id = fields.Many2one(
        related="budget_id.currency_id", store=True, readonly=True
    )

    cost_material = fields.Monetary(compute="_compute_costs", store=True)
    cost_labour = fields.Monetary(compute="_compute_costs", store=True)
    cost_direct = fields.Monetary(compute="_compute_costs", store=True)
    indirect_pct = fields.Float(default=0.0)
    cost_indirect = fields.Monetary(compute="_compute_costs", store=True)
    tax_pct = fields.Float(default=0.0)
    taxes = fields.Monetary(compute="_compute_costs", store=True)
    cost_total = fields.Monetary(compute="_compute_costs", store=True)

    cac_index_applied = fields.Float(default=1.0)
    adjusted_unit_price = fields.Monetary(compute="_compute_adjusted_unit_price", store=True)

    sequence = fields.Integer(default=10)

    cac_applies = fields.Boolean(related="product_id.cac_applies", store=True)
    x_extra = fields.Json()

    cost_type = fields.Selection(
        [
            ("materiales", "MATERIALES"),
            ("mano de obra", "MANO DE OBRA"),
            ("general", "GENERAL"),
        ],
        default="materiales",
        string="Tipo de Costo",
    )

    @api.depends(
        "qty_estimated",
        "unit_price_material",
        "unit_price_labour",
        "indirect_pct",
        "tax_pct",
    )
    def _compute_costs(self):
        for line in self:
            cost_material = (line.qty_estimated or 0.0) * (line.unit_price_material or 0.0)
            cost_labour = (line.qty_estimated or 0.0) * (line.unit_price_labour or 0.0)
            cost_direct = cost_material + cost_labour
            cost_indirect = cost_direct * ((line.indirect_pct or 0.0) / 100.0)
            taxes = (cost_direct + cost_indirect) * ((line.tax_pct or 0.0) / 100.0)
            line.cost_material = cost_material
            line.cost_labour = cost_labour
            line.cost_direct = cost_direct
            line.cost_indirect = cost_indirect
            line.taxes = taxes
            line.cost_total = cost_direct + cost_indirect + taxes

    @api.depends("unit_price_material", "unit_price_labour", "cac_index_applied")
    def _compute_adjusted_unit_price(self):
        for line in self:
            base_unit = (line.unit_price_material or 0.0) + (line.unit_price_labour or 0.0)
            line.adjusted_unit_price = base_unit * (line.cac_index_applied or 1.0)

    def name_get(self):
        result = []
        for rec in self:
            name = f"{rec.item_code or ''} - {rec.description or ''}"
            result.append((rec.id, name))
        return result

