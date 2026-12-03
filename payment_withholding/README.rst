==================
Payment Witholding
==================

.. !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
   !! This module  Automates tax withholdings on M-type !!
   !! documents for income taxes.                       !!
   !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

.. User https://shields.io for badge creation.
.. |badge1| image:: https://img.shields.io/badge/maturity-Stable-brightgreen
    :target: https://odoo-community.org/page/development-status
    :alt: Stable
.. |badge2| image:: https://img.shields.io/badge/licence-AGPL--3-blue.png
    :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
    :alt: License: AGPL-3
.. |badge3| image:: https://img.shields.io/badge/github-calyx--servicios%2Faccount--invoicing-lightgray.png?logo=github
    :target: https://github.com/calyx-servicios/account-invoicing.git
    :alt: calyx-servicios/account-invoicing.git

|badge1| |badge2| |badge3|

Calcula las retenciones de Ganancias e IVA en los pagos a proveedores que incluyen comprobantes
con leyenda "Operación sujeta a retención" (códigos AFIP 51, 52 y 53, ex comprobantes M).

Cuando la deuda a pagar incluye alguno de esos comprobantes, el pago reemplaza las retenciones de
la posición fiscal por estas dos:

* Ganancias: alícuota del impuesto sobre el neto de los comprobantes M.
* IVA: alícuota del impuesto sobre el IVA de los comprobantes M.

La base es proporcional a lo que se paga y las notas de crédito restan.

Configuration
=============

En cada compañía, en Contabilidad > Configuración > Impuestos, crear dos impuestos de retención de
proveedor y completar en Opciones avanzadas el campo "Identificador personalizado":

* "Retención de ganancias", por ejemplo con 6 %.
* "Retención de IVA", por ejemplo con 100 %.

Cada compañía admite un solo impuesto por identificador. Sin ambos impuestos no se puede validar un
pago que incluya comprobantes M.


Authors
~~~~~~~

* Calyx Servicios S.A.

Contributors
~~~~~~~~~~~~

* `Calyx Servicios S.A. <https://odoo.calyx-cloud.com.ar/>`_

  * Frankofe

Maintainers
~~~~~~~~~~~

This module is maintained by the Calyx Servicios S.A.

.. image:: https://ss-static-01.esmsv.com/id/13290/galeriaimagenes/obtenerimagen/?width=120&height=40&id=sitio_logo&ultimaModificacion=2020-05-25+21%3A45%3A05
   :alt: Calyx Servicios S.A.
   :target: https://odoo.calyx-cloud.com.ar/

CALYX SERVICIOS S.A. It is part of the PGK Consultores economic group, member of an important global network, a world organization.
The PGK Consultores group is one of the 20 largest consultant-studios in Argentina with nearly 300 professionals.

This module is part of the `Account Invoicing <https://github.com/calyx-servicios/account-invoicing>`_ project on Github.
