import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

from src.models.stubs import (
    Instrumento,
    Investigador,
    PersonalContable,
    PersonalTecnico,
    Reserva,
)
from src.services.incident_billing_service import IncidentBillingService

# ---------------------------------------------------------------------------
# Estado inicial en memoria (mismos datos de prueba que main.py)
# ---------------------------------------------------------------------------
SERVICE = IncidentBillingService()

USUARIOS = [
    Investigador("U1", "Dr. Elena Gomez", "elena@uco.es", "1234", "UCO", departamento="Chemistry"),
    Investigador("U2", "John Smith", "john@biotech.com", "1234", "Externo", nif_empresa="B99887766"),
    PersonalTecnico("T1", "Carlos Ruiz", "carlos@uco.es", "1234", "TEC-01", "Microscopy"),
    PersonalContable("C1", "Marta Lopez", "marta@uco.es", "1234", "ACC-01"),
]

INSTRUMENTOS = [
    Instrumento("I1", "Electron Microscope", "High-res SEM for surface analysis", True, 100.0, "Disponible"),
    Instrumento("I2", "X-Ray Diffractometer", "Powder diffraction system", True, 80.0, "Disponible"),
    Instrumento("I3", "Spectrophotometer UV-Vis", "Standard absorbance reader", False, 30.0, "Disponible"),
]

RESERVAS = [
    Reserva("R1", USUARIOS[0], INSTRUMENTOS[0], datetime(2026, 12, 5, 10, 0), datetime(2026, 12, 5, 12, 0), "Finalizada"),
    Reserva("R2", USUARIOS[1], INSTRUMENTOS[0], datetime(2026, 12, 6, 9, 0), datetime(2026, 12, 6, 12, 0), "Finalizada"),
    Reserva("R3", USUARIOS[1], INSTRUMENTOS[1], datetime(2026, 12, 24, 9, 0), datetime(2026, 12, 24, 12, 0), "Confirmada"),
    Reserva("R4", USUARIOS[0], INSTRUMENTOS[0], datetime(2026, 12, 26, 10, 0), datetime(2026, 12, 26, 13, 0), "Confirmada"),
]

SESION_ACTIVA = None
ULTIMAS_NOTIFICACIONES = []


def serializar_estado():
    return {
        "user": (
            {
                "id": SESION_ACTIVA.id,
                "nombre": SESION_ACTIVA.nombre_completo,
                "email": SESION_ACTIVA.correo_electronico,
                "rol": type(SESION_ACTIVA).__name__,
            }
            if SESION_ACTIVA
            else None
        ),
        "instruments": [
            {
                "id": i.id_instrumento,
                "nombre": i.nombre,
                "descripcion": i.caracteristicas,
                "tarifa_hora": i.tarifa_hora,
                "requiere_tecnico": i.requiere_tecnico,
                "estado": i.estado,
            }
            for i in INSTRUMENTOS
        ],
        "bookings": [
            {
                "id": r.id_reserva,
                "investigador": r.investigador.nombre_completo,
                "tipo": r.investigador.tipo_investigador,
                "instrumento": r.instrumento.nombre,
                "inicio": r.fecha_inicio.strftime("%Y-%m-%d %H:%M"),
                "fin": r.fecha_fin.strftime("%Y-%m-%d %H:%M"),
                "estado": r.estado_reserva,
            }
            for r in RESERVAS
        ],
        "notifications": ULTIMAS_NOTIFICACIONES,
    }


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SG-CICT | Scientific Instrumentation Management (UCO)</title>
  <style>
    :root {
      --bg: #0f172a;
      --card: #1e293b;
      --card-hover: #273549;
      --border: #334155;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --primary: #3b82f6;
      --primary-hover: #2563eb;
      --success: #10b981;
      --warning: #f59e0b;
      --danger: #ef4444;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
    body { background: var(--bg); color: var(--text); min-height: 100vh; }
    header {
      background: #0b1220; border-bottom: 1px solid var(--border);
      padding: 1rem 2rem; display: flex; justify-content: space-between; align-items: center;
    }
    .brand { display: flex; align-items: center; gap: 0.75rem; }
    .badge-uco {
      background: var(--primary); color: #fff; font-weight: 700; font-size: 0.75rem;
      padding: 0.25rem 0.6rem; border-radius: 999px; letter-spacing: 0.05em;
    }
    main { max-width: 1100px; margin: 2rem auto; padding: 0 1.25rem; }
    .card {
      background: var(--card); border: 1px solid var(--border);
      border-radius: 12px; padding: 1.5rem; margin-bottom: 1.5rem;
    }
    .card h2 { font-size: 1.15rem; margin-bottom: 1rem; display: flex; align-items: center; gap: 0.5rem; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1rem; }
    input, select, textarea {
      width: 100%; padding: 0.65rem 0.85rem; margin-top: 0.35rem; margin-bottom: 0.9rem;
      background: #0f172a; border: 1px solid var(--border); border-radius: 8px; color: var(--text); font-size: 0.95rem;
    }
    label { font-size: 0.85rem; color: var(--muted); }
    button {
      background: var(--primary); color: #fff; border: none; border-radius: 8px;
      padding: 0.65rem 1.1rem; font-weight: 600; cursor: pointer; font-size: 0.9rem; transition: 0.15s;
    }
    button:hover { background: var(--primary-hover); }
    button.danger { background: var(--danger); }
    button.danger:hover { background: #dc2626; }
    button.secondary { background: #334155; }
    button.secondary:hover { background: #475569; }
    .tabs { display: flex; gap: 0.5rem; margin-bottom: 1.5rem; flex-wrap: wrap; }
    .tab { background: var(--card); border: 1px solid var(--border); color: var(--muted); }
    .tab.active { background: var(--primary); color: #fff; border-color: var(--primary); }
    table { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
    th, td { text-align: left; padding: 0.7rem 0.5rem; border-bottom: 1px solid var(--border); }
    th { color: var(--muted); font-weight: 600; font-size: 0.8rem; text-transform: uppercase; }
    .pill {
      display: inline-block; padding: 0.2rem 0.55rem; border-radius: 999px;
      font-size: 0.75rem; font-weight: 600;
    }
    .pill-ok { background: rgba(16,185,129,0.18); color: #34d399; }
    .pill-warn { background: rgba(245,158,11,0.18); color: #fbbf24; }
    .pill-err { background: rgba(239,68,68,0.18); color: #f87171; }
    .alert {
      padding: 0.85rem 1rem; border-radius: 8px; margin-bottom: 1rem;
      background: rgba(59,130,246,0.15); border: 1px solid rgba(59,130,246,0.4); font-size: 0.9rem;
    }
    .alert-err { background: rgba(239,68,68,0.15); border-color: rgba(239,68,68,0.4); color: #fca5a5; }
    .hidden { display: none !important; }
    .demo-accounts { font-size: 0.8rem; color: var(--muted); margin-top: 1rem; line-height: 1.6; }
    code { background: #0f172a; padding: 0.1rem 0.35rem; border-radius: 4px; color: #93c5fd; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span class="badge-uco">UCO · CICT</span>
      <strong>SG-CICT</strong>
      <span style="color:var(--muted);font-size:0.85rem;">Scientific Instrumentation System</span>
    </div>
    <div id="user-bar" class="hidden" style="display:flex;align-items:center;gap:1rem;">
      <span id="user-label" style="font-size:0.9rem;color:var(--muted);"></span>
      <button class="secondary" onclick="logout()">Sign Out</button>
    </div>
  </header>

  <main>
    <div id="toast" class="alert hidden"></div>

    <!-- LOGIN VIEW -->
    <div id="login-view" class="card" style="max-width:440px;margin:4rem auto;">
      <h2>Sign in to SG-CICT</h2>
      <p style="font-size:0.85rem;color:var(--muted);margin-bottom:1.25rem;">
        Single-session security control enabled (RNF-04). Interface in English (RNF-02).
      </p>
      <label>Email</label>
      <input id="email" type="email" value="elena@uco.es" placeholder="user@uco.es" />
      <label>Password</label>
      <input id="password" type="password" value="1234" placeholder="••••" />
      <button style="width:100%;" onclick="login()">Sign In</button>
      <div class="demo-accounts">
        <strong>Demo accounts (password: <code>1234</code>):</strong><br/>
        • UCO Researcher: <code>elena@uco.es</code><br/>
        • External Researcher: <code>john@biotech.com</code><br/>
        • Technical Staff: <code>carlos@uco.es</code><br/>
        • Accounting Staff: <code>marta@uco.es</code>
      </div>
    </div>

    <!-- APP VIEW -->
    <div id="app-view" class="hidden">
      <div class="tabs">
        <button class="tab active" onclick="showTab('dashboard', this)">Instruments & Bookings</button>
        <button class="tab" onclick="showTab('booking', this)">New Booking</button>
        <button class="tab" onclick="showTab('incident', this)">Report Breakdown (CU-05)</button>
        <button class="tab" onclick="showTab('billing', this)">Monthly Billing (CU-10)</button>
        <button class="tab" onclick="showTab('support', this)">Privacy & Support (RNF-01/05)</button>
      </div>

      <!-- DASHBOARD -->
      <section id="tab-dashboard">
        <div class="card">
          <h2>Equipment Catalog</h2>
          <div style="overflow-x:auto;">
            <table>
              <thead>
                <tr><th>ID</th><th>Instrument</th><th>Description</th><th>Rate/h</th><th>Technician</th><th>Status</th></tr>
              </thead>
              <tbody id="instruments-body"></tbody>
            </table>
          </div>
        </div>
        <div class="card">
          <h2>Active & Historical Bookings</h2>
          <div style="overflow-x:auto;">
            <table>
              <thead>
                <tr><th>ID</th><th>Researcher</th><th>Type</th><th>Instrument</th><th>Start</th><th>End</th><th>Status</th></tr>
              </thead>
              <tbody id="bookings-body"></tbody>
            </table>
          </div>
        </div>
      </section>
      <!-- NEW BOOKING -->
      <section id="tab-booking" class="hidden">
        <div class="card">
          <h2>Create New Booking</h2>
          <p style="font-size:0.85rem;color:var(--muted);margin-bottom:1rem;">
            Book an available instrument for the currently signed-in researcher.
          </p>
          <label>Select Instrument</label>
          <select id="book-instrument"></select>
          <div class="grid">
            <div>
              <label>Start Date & Time</label>
              <input id="book-start" type="datetime-local" value="2026-12-28T10:00" />
            </div>
            <div>
              <label>End Date & Time</label>
              <input id="book-end" type="datetime-local" value="2026-12-28T12:00" />
            </div>
          </div>
          <button onclick="createBooking()">Confirm Booking</button>
        </div>
      </section>

      <!-- CU-05 INCIDENT -->
      <section id="tab-incident" class="hidden">
        <div class="card">
          <h2>Report Equipment Breakdown (CU-05)</h2>
          <p style="font-size:0.85rem;color:var(--muted);margin-bottom:1rem;">
            Changes instrument status to <strong>En_Reparacion</strong>, automatically cancels future confirmed bookings (fee waived), and dispatches English alerts.
          </p>
          <label>Select Instrument</label>
          <select id="inc-instrument"></select>
          <label>Fault Description</label>
          <textarea id="inc-desc" rows="3" placeholder="e.g., Vacuum pump pressure drop during startup..."></textarea>
          <button class="danger" onclick="reportIncident()">Report Breakdown & Cancel Future Bookings</button>
        </div>
        <div class="card">
          <h2>Dispatched Email Notifications (English · RNF-02)</h2>
          <div id="notifications-box" style="font-size:0.88rem;color:var(--muted);">No alerts sent yet.</div>
        </div>
      </section>

      <!-- CU-10 BILLING -->
      <section id="tab-billing" class="hidden">
        <div class="card">
          <h2>Generate Monthly Billing Report (CU-10)</h2>
          <p style="font-size:0.85rem;color:var(--muted);margin-bottom:1rem;">
            Applies <strong>50% discount</strong> to UCO researchers and <strong>100% rate</strong> to external companies. Cancelled/annulled bookings are excluded.
          </p>
          <div style="display:flex;gap:0.75rem;align-items:flex-end;flex-wrap:wrap;">
            <div style="flex:1;min-width:200px;">
              <label>Billing Month (YYYY-MM)</label>
              <input id="bill-month" value="2026-12" style="margin-bottom:0;" />
            </div>
            <button onclick="generateBilling()">Generate Report</button>
          </div>
        </div>
        <div id="billing-results" class="hidden">
          <div class="grid">
            <div class="card">
              <h2>Hours by Department / Company</h2>
              <table id="hours-table"><thead><tr><th>Group</th><th>Hours</th></tr></thead><tbody></tbody></table>
            </div>
            <div class="card">
              <h2>Issued Invoices</h2>
              <table id="invoices-table"><thead><tr><th>ID</th><th>Researcher</th><th>Gross</th><th>Discount</th><th>Final</th></tr></thead><tbody></tbody></table>
            </div>
          </div>
        </div>
      </section>

      <!-- SUPPORT & GDPR -->
      <section id="tab-support" class="hidden">
        <div class="grid">
          <div class="card">
            <h2>Privacy Policy & GDPR (RNF-01)</h2>
            <p style="font-size:0.9rem;color:var(--muted);line-height:1.6;">
              Personal and institutional data processed in SG-CICT strictly complies with EU Regulation 2016/679 (GDPR) and Spanish LOPDGDD regulations. Data is retained exclusively for equipment booking traceability, safety auditing, and monthly internal/external billing.
            </p>
          </div>
          <div class="card">
            <h2>Direct Support Channel (RNF-05)</h2>
            <p style="font-size:0.9rem;color:var(--muted);line-height:1.8;">
              <strong>24/7 Technical Desk:</strong> +34 957 218 000<br/>
              <strong>Email Support:</strong> <code>cict-support@uco.es</code><br/>
              <strong>Location:</strong> Rabanales Campus, Building C6, Córdoba
            </p>
          </div>
        </div>
      </section>
    </div>
  </main>

  <script>
    function showToast(msg, isError = false) {
      const el = document.getElementById('toast');
      el.textContent = msg;
      el.className = 'alert' + (isError ? ' alert-err' : '');
      setTimeout(() => el.classList.add('hidden'), 5000);
    }

    function showTab(name, btn) {
      document.querySelectorAll('main section').forEach(s => s.classList.add('hidden'));
      document.getElementById('tab-' + name).classList.remove('hidden');
      document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
      if (btn) btn.classList.add('active');
    }

    function statusPill(status) {
      if (status === 'Disponible' || status === 'Finalizada') return `<span class="pill pill-ok">${status}</span>`;
      if (status === 'Confirmada') return `<span class="pill pill-warn">${status}</span>`;
      return `<span class="pill pill-err">${status}</span>`;
    }

    async function createBooking() {
      const instrument_id = document.getElementById('book-instrument').value;
      const start = document.getElementById('book-start').value;
      const end = document.getElementById('book-end').value;
      if (!instrument_id || !start || !end) return showToast('Please fill in all fields.', true);
      const res = await fetch('/api/booking', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ instrument_id, start, end })
      });
      const data = await res.json();
      if (!res.ok) return showToast(data.error || 'Could not create booking.', true);
      showToast(`Booking ${data.id} confirmed!`);
      refreshState();
    }
    
    async function refreshState() {
      const res = await fetch('/api/state');
      const data = await res.json();
      if (data.user) {
        document.getElementById('login-view').classList.add('hidden');
        document.getElementById('app-view').classList.remove('hidden');
        document.getElementById('user-bar').classList.remove('hidden');
        document.getElementById('user-label').textContent = `${data.user.nombre} (${data.user.rol})`;
      } else {
        document.getElementById('login-view').classList.remove('hidden');
        document.getElementById('app-view').classList.add('hidden');
        document.getElementById('user-bar').classList.add('hidden');
      }

      document.getElementById('instruments-body').innerHTML = data.instruments.map(i => `
        <tr>
          <td><code>${i.id}</code></td>
          <td><strong>${i.nombre}</strong></td>
          <td style="color:var(--muted)">${i.descripcion}</td>
          <td>€${i.tarifa_hora.toFixed(2)}</td>
          <td>${i.requiere_tecnico ? 'Required (48h)' : 'No'}</td>
          <td>${statusPill(i.estado)}</td>
        </tr>`).join('');

      document.getElementById('bookings-body').innerHTML = data.bookings.map(b => `
        <tr>
          <td><code>${b.id}</code></td>
          <td>${b.investigador}</td>
          <td>${b.tipo}</td>
          <td>${b.instrumento}</td>
          <td>${b.inicio}</td>
          <td>${b.fin}</td>
          <td>${statusPill(b.estado)}</td>
        </tr>`).join('');

      const sel = document.getElementById('inc-instrument');
      const bookSel = document.getElementById('book-instrument');
      bookSel.innerHTML = data.instruments.map(i =>
        `<option value="${i.id}" ${i.estado !== 'Disponible' ? 'disabled' : ''}>${i.id} — ${i.nombre} (${i.estado})</option>`
      ).join('');
      sel.innerHTML = data.instruments.map(i =>
        `<option value="${i.id}">${i.id} — ${i.nombre} (${i.estado})</option>`
      ).join('');

      const nBox = document.getElementById('notifications-box');
      if (data.notifications.length) {
        nBox.innerHTML = data.notifications.map(n => `
          <div style="padding:0.75rem;border:1px solid var(--border);border-radius:8px;margin-bottom:0.5rem;background:#0f172a;">
            <strong>To:</strong> ${n.to}<br/>
            <strong>Subject:</strong> ${n.subject}<br/>
            <span style="color:var(--muted)">${n.body}</span>
          </div>`).join('');
      }
    }

    async function login() {
      const email = document.getElementById('email').value.trim();
      const password = document.getElementById('password').value.trim();
      const res = await fetch('/api/login', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ email, password })
      });
      const data = await res.json();
      if (!res.ok) return showToast(data.error || 'Login failed', true);
      showToast('Signed in successfully.');
      refreshState();
    }

    async function logout() {
      await fetch('/api/logout', { method: 'POST' });
      showToast('Session closed.');
      refreshState();
    }

    async function reportIncident() {
      const instrument_id = document.getElementById('inc-instrument').value;
      const description = document.getElementById('inc-desc').value.trim();
      if (!description) return showToast('Please enter a fault description.', true);
      const res = await fetch('/api/incident', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ instrument_id, description })
      });
      const data = await res.json();
      if (!res.ok) return showToast(data.error, true);
      document.getElementById('inc-desc').value = '';
      showToast(`Breakdown reported! Cancelled ${data.cancelled_count} future booking(s) and sent ${data.notifications_count} alert(s).`);
      refreshState();
    }

    async function generateBilling() {
      const month = document.getElementById('bill-month').value.trim();
      const res = await fetch('/api/billing', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ month })
      });
      const data = await res.json();
      if (!res.ok) return showToast(data.error, true);
      document.getElementById('billing-results').classList.remove('hidden');

      document.querySelector('#hours-table tbody').innerHTML = Object.entries(data.hours).map(([g, h]) =>
        `<tr><td>${g}</td><td><strong>${h.toFixed(1)} h</strong></td></tr>`
      ).join('') || '<tr><td colspan="2" style="color:var(--muted)">No finalized bookings for this month.</td></tr>';

      document.querySelector('#invoices-table tbody').innerHTML = data.invoices.map(f =>
        `<tr><td><code>${f.id}</code></td><td>${f.investigador}</td><td>€${f.bruto.toFixed(2)}</td><td>${(f.descuento*100).toFixed(0)}%</td><td><strong>€${f.final.toFixed(2)}</strong></td></tr>`
      ).join('') || '<tr><td colspan="5" style="color:var(--muted)">No invoices issued.</td></tr>';
      showToast(`Billing report generated for ${month}.`);
    }

    refreshState();
  </script>
</body>
</html>
"""


class SGCICTHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length).decode("utf-8")) if length else {}

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path == "/api/state":
            self._send_json(serializar_estado())
        else:
            self._send_json({"error": "Not found"}, 404)

    def do_POST(self):
        global SESION_ACTIVA, ULTIMAS_NOTIFICACIONES
        path = urlparse(self.path).path
        data = self._read_json()

        if path == "/api/login":
            if SESION_ACTIVA is not None:
                return self._send_json({"error": "Another session is already active (RNF-04). Sign out first."}, 409)
            email = data.get("email", "")
            password = data.get("password", "")
            user = next(
            (u for u in USUARIOS if u.correo_electronico == email and u.contrasena == password),
            None,
            )
            if not user:
                return self._send_json({"error": "Invalid email or password."}, 401)
            SESION_ACTIVA = user
            return self._send_json({"ok": True})

        if path == "/api/logout":
            SESION_ACTIVA = None
            return self._send_json({"ok": True})

        if path == "/api/booking":
            if SESION_ACTIVA is None:
                return self._send_json({"error": "Authentication required."}, 401)
            inst = next((i for i in INSTRUMENTOS if i.id_instrumento == data.get("instrument_id")), None)
            if not inst:
                return self._send_json({"error": "Instrument not found."}, 404)
            if inst.estado != "Disponible":
                return self._send_json({"error": f"Instrument is currently {inst.estado}."}, 400)
            try:
                inicio = datetime.fromisoformat(data.get("start", ""))
                fin = datetime.fromisoformat(data.get("end", ""))
            except ValueError:
                return self._send_json({"error": "Invalid date/time format."}, 400)
            if fin <= inicio:
                return self._send_json({"error": "End time must be after start time."}, 400)
            nuevo_id = f"R{len(RESERVAS) + 1}"
            RESERVAS.append(Reserva(nuevo_id, SESION_ACTIVA, inst, inicio, fin, "Confirmada"))
            return self._send_json({"ok": True, "id": nuevo_id})

        if path == "/api/incident":
            if SESION_ACTIVA is None:
                return self._send_json({"error": "Authentication required."}, 401)
            inst = next((i for i in INSTRUMENTOS if i.id_instrumento == data.get("instrument_id")), None)
            if not inst:
                return self._send_json({"error": "Instrument not found."}, 404)
            tecnicos = [u for u in USUARIOS if isinstance(u, PersonalTecnico)]
            anuladas, notifs = SERVICE.reportar_averia(
                instrumento=inst,
                descripcion=data.get("description", "Reported via Web UI"),
                reportado_por=SESION_ACTIVA,
                todas_las_reservas=RESERVAS,
                tecnicos=tecnicos,
                ahora=datetime(2026, 12, 19, 12, 0),
            )
            ULTIMAS_NOTIFICACIONES = notifs + ULTIMAS_NOTIFICACIONES
            return self._send_json({
                "cancelled_count": len(anuladas),
                "notifications_count": len(notifs),
            })

        if path == "/api/billing":
            if SESION_ACTIVA is None:
                return self._send_json({"error": "Authentication required."}, 401)
            month = data.get("month", "2026-12")
            facturas, horas = SERVICE.generar_facturacion_mensual(month, RESERVAS)
            return self._send_json({
                "hours": horas,
                "invoices": [
                    {
                        "id": f.id_factura,
                        "investigador": f.investigador.nombre_completo,
                        "bruto": f.importe_total,
                        "descuento": f.descuento_aplicado,
                        "final": f.importe_final,
                    }
                    for f in facturas
                ],
            })

        self._send_json({"error": "Not found"}, 404)

    def log_message(self, format, *args):
        return  # Mantiene limpia la consola


if __name__ == "__main__":
    server = HTTPServer(("localhost", 8000), SGCICTHandler)
    print("SG-CICT Web UI running at http://localhost:8000 (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")