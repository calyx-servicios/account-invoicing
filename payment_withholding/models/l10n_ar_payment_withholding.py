from odoo import models


class L10nArPaymentWithholding(models.Model):
    _inherit = "l10n_ar.payment.withholding"

    def _get_m_withholdings(self):
        return self._l10n_ar_get_computable_withholdings().filtered(
            lambda x: x.partner_type == "supplier"
            and x.tax_id.custom_identifier
            and x.payment_id._get_m_document_lines()
        )

    def _compute_base_amount(self):
        m_withholdings = self._get_m_withholdings()
        super(L10nArPaymentWithholding, self - m_withholdings)._compute_base_amount()
        for wth in m_withholdings:
            pay = wth.payment_id
            untaxed, total = pay._get_m_document_amounts()
            base = untaxed if wth.tax_id.custom_identifier == "income_tax" else total - untaxed
            wth.base_amount = pay.company_currency_id.round(
                base * pay._get_m_paid_ratio() * pay._get_withholding_rate()
            )

    def _compute_amount(self):
        m_withholdings = self._get_m_withholdings()
        super(L10nArPaymentWithholding, self - m_withholdings)._compute_amount()
        for wth in m_withholdings:
            wth.amount = wth.currency_id.round(wth.base_amount * wth.tax_id.amount / 100.0)
            wth.ref = False
