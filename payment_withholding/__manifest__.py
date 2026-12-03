{
    "name": "Payment Witholding",
    "summary": "Calcula las retenciones de Ganancias e IVA en pagos de comprobantes M",
    "author": "Calyx Servicios S.A.",
    "maintainers": ["Frankofe"],
    "website": "https://odoo.calyx-cloud.com.ar/",
    "license": "AGPL-3",
    "category": "Purchase",
    "version": "19.0.1.0.0",
    "development_status": "Production/Stable",
    "application": False,
    "installable": True,
    "depends": [
        "l10n_ar_tax",
    ],
    "data": [
        "views/account_tax.xml",
    ],
}
