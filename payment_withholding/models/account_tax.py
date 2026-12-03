from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AccountTax(models.Model):
    _inherit = "account.tax"

    custom_identifier = fields.Selection(
        selection=[
            ("income_tax", "Income Tax Withholding"),
            ("vat_withholding", "VAT Withholding"),
        ],
        string="Custom Identifier",
    )

    @api.constrains("custom_identifier", "company_id")
    def _check_unique_custom_identifier(self):
        for record in self.filtered(lambda x: x.custom_identifier and x.company_id):
            duplicated = self.search_count([
                ("custom_identifier", "=", record.custom_identifier),
                ("company_id", "=", record.company_id.id),
                ("id", "!=", record.id),
            ])
            if duplicated:
                raise ValidationError(self.env._(
                    "There can be only one tax with the custom identifier %s per company.",
                    record.custom_identifier,
                ))
