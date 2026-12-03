from odoo import Command, fields
from odoo.exceptions import UserError
from odoo.tests import tagged

from odoo.addons.l10n_ar_withholding.tests.test_withholding_ar_ri import TestArWithholdingArRi


@tagged("post_install_l10n", "post_install", "-at_install")
class TestPaymentWithholdingM(TestArWithholdingArRi):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.today = fields.Date.today()
        cls.bank_journal = cls.env["account.journal"].search([
            ("company_id", "=", cls.company_ri.id),
            ("type", "=", "bank"),
        ], limit=1)
        cls.tax_income_m = cls.tax_wth_test_1.copy({
            "name": "Retención Ganancias Factura M",
            "amount": 6.0,
            "custom_identifier": "income_tax",
        })
        cls.tax_vat_m = cls.tax_wth_test_2.copy({
            "name": "Retención IVA Factura M",
            "amount": 100.0,
            "custom_identifier": "vat_withholding",
        })

    def _create_move(self, move_type, document_type, number, price):
        move = self.env["account.move"].create({
            "move_type": move_type,
            "partner_id": self.res_partner_adhoc.id,
            "company_id": self.company_ri.id,
            "invoice_date": self.today,
            "l10n_latam_document_type_id": self.env.ref(document_type).id,
            "l10n_latam_document_number": number,
            "invoice_line_ids": [Command.create({
                "product_id": self.product_a.id,
                "quantity": 1,
                "price_unit": price,
                "tax_ids": [Command.set(self.tax_21.ids)],
            })],
        })
        move.action_post()
        return move

    def _create_payment(self, moves, amount=None):
        context = moves.action_register_payment()["context"]
        return self.env["account.payment"].with_context(**context).create({
            "journal_id": self.bank_journal.id,
            "amount": amount if amount is not None else sum(moves.mapped("amount_residual")),
            "date": self.today,
        })

    def _line(self, payment, tax):
        return payment.l10n_ar_withholding_line_ids.filtered(lambda x: x.tax_id == tax)

    def test_m_invoice_full_payment(self):
        invoice = self._create_move("in_invoice", "l10n_ar.dc_m_f", "1-1", 1000.0)
        payment = self._create_payment(invoice)

        m_taxes = self.tax_income_m | self.tax_vat_m
        self.assertEqual(payment.l10n_ar_withholding_line_ids.tax_id, m_taxes)
        self.assertEqual(self._line(payment, self.tax_income_m).base_amount, 1000.0)
        self.assertEqual(self._line(payment, self.tax_income_m).amount, 60.0)
        self.assertEqual(self._line(payment, self.tax_vat_m).base_amount, 210.0)
        self.assertEqual(self._line(payment, self.tax_vat_m).amount, 210.0)

    def test_m_invoice_partial_payment(self):
        invoice = self._create_move("in_invoice", "l10n_ar.dc_m_f", "1-2", 1000.0)
        payment = self._create_payment(invoice)
        payment.unreconciled_amount = -payment.selected_debt / 2

        self.assertEqual(self._line(payment, self.tax_income_m).base_amount, 500.0)
        self.assertEqual(self._line(payment, self.tax_income_m).amount, 30.0)
        self.assertEqual(self._line(payment, self.tax_vat_m).base_amount, 105.0)
        self.assertEqual(self._line(payment, self.tax_vat_m).amount, 105.0)

    def test_m_credit_note_subtracts(self):
        invoice = self._create_move("in_invoice", "l10n_ar.dc_m_f", "1-3", 1000.0)
        refund = self._create_move("in_refund", "l10n_ar.dc_m_nc", "1-4", 200.0)
        payment = self._create_payment(invoice | refund, amount=968.0)

        self.assertEqual(self._line(payment, self.tax_income_m).base_amount, 800.0)
        self.assertEqual(self._line(payment, self.tax_vat_m).base_amount, 168.0)

    def test_non_m_invoice_keeps_standard_withholdings(self):
        invoice = self._create_move("in_invoice", "l10n_ar.dc_a_f", "1-5", 1000.0)
        payment = self._create_payment(invoice)

        m_taxes = self.tax_income_m | self.tax_vat_m
        self.assertFalse(payment.l10n_ar_withholding_line_ids.tax_id & m_taxes)

    def test_missing_m_tax_blocks_post(self):
        self.tax_vat_m.custom_identifier = False
        invoice = self._create_move("in_invoice", "l10n_ar.dc_m_f", "1-6", 1000.0)
        payment = self._create_payment(invoice)

        with self.assertRaises(UserError):
            payment.action_post()

    def test_custom_identifier_unique_per_company(self):
        with self.assertRaises(Exception):
            self.tax_wth_test_1.copy({"custom_identifier": "income_tax"})
