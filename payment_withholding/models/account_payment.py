from odoo import Command, api, models
from odoo.exceptions import UserError

M_DOCUMENT_CODES = ("51", "52", "53")
M_IDENTIFIERS = ("income_tax", "vat_withholding")


class AccountPayment(models.Model):
    _inherit = "account.payment"

    def _get_m_document_lines(self):
        self.ensure_one()
        return self.to_pay_move_line_ids._origin.filtered(
            lambda x: x.move_id.l10n_latam_document_type_id.code in M_DOCUMENT_CODES
        )

    def _get_m_withholding_taxes(self):
        self.ensure_one()
        return self.env["account.tax"].search([
            ("company_id", "=", self.company_id.id),
            ("custom_identifier", "in", M_IDENTIFIERS),
        ])

    def _get_m_document_amounts(self):
        self.ensure_one()
        foreign = (
            self.destination_currency_id
            and self.destination_currency_id != self.company_currency_id
        )
        sign = -1.0 if self.payment_type == "outbound" else 1.0
        untaxed = total = 0.0
        for line in self._get_m_document_lines():
            residual = line.amount_residual_currency if foreign else line.amount_residual
            total += residual
            untaxed += residual * line.move_id._get_tax_factor()
        return untaxed * sign, total * sign

    def _get_m_paid_ratio(self):
        self.ensure_one()
        if self.selected_debt > 0 and self.to_pay_amount < self.selected_debt:
            return max(self.to_pay_amount, 0.0) / self.selected_debt
        return 1.0

    @api.depends("to_pay_move_line_ids")
    def _compute_l10n_ar_withholding_line_ids(self):
        res = super()._compute_l10n_ar_withholding_line_ids()
        payments = self.filtered(
            lambda x: x.partner_type == "supplier"
            and x.state == "draft"
            and x._get_m_document_lines()
        )
        for rec in payments:
            rec.l10n_ar_withholding_line_ids = [Command.clear()] + [
                Command.create({"tax_id": tax.id}) for tax in rec._get_m_withholding_taxes()
            ]
        return res

    def action_post(self):
        for rec in self.filtered(lambda x: x.partner_type == "supplier"):
            if not rec._get_m_document_lines():
                continue
            identifiers = set(rec._get_m_withholding_taxes().mapped("custom_identifier"))
            if identifiers != set(M_IDENTIFIERS):
                raise UserError(self.env._(
                    "Income Tax or VAT Withholding not found for the company %s. Please make "
                    "sure you have set up the appropriate taxes.",
                    rec.company_id.name,
                ))
        return super().action_post()
