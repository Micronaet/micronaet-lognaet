# -*- coding: utf-8 -*-
###############################################################################
#
# OpenERP, Open Source Management Solution
# Copyright (C) 2001-2015 Micronaet S.r.l. (<http://www.micronaet.it>)
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.
#
###############################################################################

import os
import sys
import logging
import openerp
import openerp.netsvc as netsvc
import openerp.addons.decimal_precision as dp
from openerp.osv import fields, osv, expression, orm
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from openerp import SUPERUSER_ID
from openerp import tools
from openerp.tools.translate import _
from openerp.tools.float_utils import float_round as round
from openerp.tools import (DEFAULT_SERVER_DATE_FORMAT, 
    DEFAULT_SERVER_DATETIME_FORMAT, 
    DATETIME_FORMATS_MAP, 
    float_compare)


_logger = logging.getLogger(__name__)

class LognaetMovement(orm.Model):
    """ Default object for manage movement modifications
    """
    _name = 'lognaet.movement'
    _description = 'Log movement'
    _order = 'id desc'
    
    _columns = {
        'name': fields.char('Riferimento', size=50),
        'cause': fields.selection([
            ('1', 'Cancellazione'),
            ('2', 'Variazione (Q)'),
            ('3', 'Variazione (Prezzo)'),
            ('4', 'Variazione (Sconto)'),
            ('5', 'Aggiunta'),
            ], 'Operazione'),
        'hostname': fields.char('PC', size=30),
        'username': fields.char('Utente', size=30),
        'document': fields.char('Documento', size=15), # TODO selection!!
        #'series': fields.char('Series', size=2),
        #'number': fields.char('Number', size=15),
        'article': fields.char('Prodotto', size=20),
        'lot': fields.char('Lotto', size=18),
        'code': fields.char('Codice Partner', size=10),
        'date': fields.date('Data'),
        'year': fields.char('Anno', size=4),
        'previous': fields.char('Precedente', size=15),
        'current': fields.char('CAttuale', size=15),
        'timestamp': fields.datetime('Timestamp'),
        }
        
    _defaults = {
        'timestamp': lambda *a: datetime.now().strftime(DEFAULT_SERVER_DATETIME_FORMAT),
        }    
    
class LognaetOrder(orm.Model):
    """ Default object for manage order statistics
    """
    _name = 'lognaet.order'
    _description = 'Log order'
    _order = 'id desc'

    _columns = {
        'name': fields.char('Riferimento', size=100),

        'hostname': fields.char('PC', size=30),
        'username': fields.char('Utente', size=30),

        'user': fields.char('Login Mexal', size=30),
        'type': fields.selection([
            ('ModOC', 'Modifica'),
            ('InsOC', 'Inserimento'),
            ], 'Type'),
        'start': fields.char('Inizio', size=10),
        'end': fields.char('Fime', size=10),
        'date': fields.date('Data'),
        'total': fields.integer('# Righe'),

        'timestamp': fields.datetime('Timestamp'),
        }
        
    _defaults = {
        'timestamp': lambda *a: datetime.now().strftime(DEFAULT_SERVER_DATETIME_FORMAT),
        }
