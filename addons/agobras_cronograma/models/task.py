from odoo import api, fields, models


class ProjectTask(models.Model):
    _inherit = "project.task"

    rubro_id = fields.Many2one("agobras.rubro")
    start_date = fields.Date()
    end_date = fields.Date()
    duration_months = fields.Integer(compute="_compute_duration", store=True)
    planned_value = fields.Monetary(compute="_compute_planned_value", store=True)
    currency_id = fields.Many2one("res.currency", default=lambda s: s.env.company.currency_id.id)
    dependency_ids = fields.Many2many("project.task", "agobras_task_dependency_rel", "task_id", "dependency_id", string="Dependencias")

    @api.depends("start_date", "end_date")
    def _compute_duration(self):
        for t in self:
            if t.start_date and t.end_date:
                months = (t.end_date.year - t.start_date.year) * 12 + (t.end_date.month - t.start_date.month) + 1
                t.duration_months = max(months, 1)
            else:
                t.duration_months = 0

    @api.depends("project_id", "rubro_id")
    def _compute_planned_value(self):
        for t in self:
            budgets = self.env["agobras.budget"].search([("project_id", "=", t.project_id.id)])
            lines = budgets.mapped("line_ids")
            # Distribución simple: PV proporcional al número de tareas del proyecto
            pv_total = sum(lines.mapped("cost_total"))
            task_count = self.search_count([("project_id", "=", t.project_id.id)]) or 1
            t.planned_value = pv_total / task_count

