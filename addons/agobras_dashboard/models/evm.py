from datetime import date
from dateutil.relativedelta import relativedelta
from odoo import api, fields, models


class AgobrasEVM(models.Model):
    _name = "agobras.evm"
    _description = "EVM mensual por proyecto"
    _order = "period"

    project_id = fields.Many2one("project.project", required=True, index=True)
    period = fields.Date(required=True)
    pv = fields.Monetary(string="PV acumulado")
    ev = fields.Monetary(string="EV acumulado")
    ac = fields.Monetary(string="AC acumulado")
    cpi = fields.Float(compute="_compute_kpis", store=True)
    spi = fields.Float(compute="_compute_kpis", store=True)
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id.id)

    _sql_constraints = [
        ("agobras_evm_period_project_uniq", "unique(project_id, period)", "Ya existe EVM para ese período."),
    ]

    @api.depends("ev", "ac", "pv")
    def _compute_kpis(self):
        for rec in self:
            rec.cpi = rec.ev / rec.ac if rec.ac else 0.0
            rec.spi = rec.ev / rec.pv if rec.pv else 0.0

    @api.model
    def _compute_monthly(self):
        """Recalcula PV/EV/AC acumulados por proyecto y mes basado en:
        - PV: suma planificada proporcional a líneas (simplificado: costo total hasta periodo fin)
        - EV: costo total * % certificada acumulada
        - AC: facturas proveedor imputadas a líneas (simplificado: 0 si no hay integración)
        """
        projects = self.env["project.project"].search([])
        for project in projects:
            budgets = self.env["agobras.budget"].search([("project_id", "=", project.id)])
            if not budgets:
                continue
            start = min(budgets.mapped("date_start")) or date.today()
            end = max(budgets.mapped("date_end")) or date.today()
            period = start.replace(day=1)
            pv_acc = ev_acc = ac_acc = 0.0
            while period <= end:
                month_end = (period + relativedelta(day=31))
                # PV simplificado: líneas cuyo fin de presupuesto <= month_end
                lines = budgets.mapped("line_ids")
                pv_month = sum(lines.mapped("cost_total")) / max(((end.year - start.year) * 12 + (end.month - start.month) + 1), 1)
                pv_acc += pv_month

                # EV: porcentaje certificado acumulado sobre costo_direct
                progresses = self.env["agobras.progress"].search([
                    ("date", "<=", month_end),
                    ("budget_line_id", "in", lines.ids),
                ])
                ev_acc = 0.0
                for line in lines:
                    percent = sum(progresses.filtered(lambda p: p.budget_line_id.id == line.id).mapped("percent_of_line"))
                    percent = min(percent, 100.0)
                    ev_acc += (line.cost_direct or 0.0) * percent / 100.0

                # AC: integrar con account (placeholder 0.0)
                ac_acc = ac_acc  # sin cambio en este mínimo

                rec = self.search([("project_id", "=", project.id), ("period", "=", period)], limit=1)
                vals = {"pv": pv_acc, "ev": ev_acc, "ac": ac_acc}
                if rec:
                    rec.write(vals)
                else:
                    self.create({"project_id": project.id, "period": period, **vals})
                period = (period + relativedelta(months=1)).replace(day=1)

