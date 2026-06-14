from flask import Flask, request, jsonify, session
from datetime import date

app = Flask(__name__)
app.secret_key = 'business_secret_key_2024'

# ── In-memory data (replace with MySQL cursor calls in production) ────────────
shops = [
    {"id": 1, "area": "Connaught Place", "shop_name": "Ram Traders", "cont_num": "9876543210", "what_num": "9876543210"},
    {"id": 2, "area": "Lajpat Nagar",    "shop_name": "Shyam Store",  "cont_num": "9123456789", "what_num": "9123456789"},
]
orders = [
    {"id": 1, "area": "Connaught Place", "date": "2026-06-01", "item": "20-20 BUTTER(200G)-5,20-20 CASHEW(200G)-3,"},
    {"id": 2, "area": "Lajpat Nagar",    "date": "2026-06-05", "item": "20-20 CASHEW (25G+10G)-10,"},
    {"id": 1, "area": "Connaught Place", "date": "2026-06-10", "item": "20-20 BUTTER(30+10G)-20,20-20 CASHEW (50+20G)-8,"},
]
product_list = [
    '20-20 BUTTER(200G)', '20-20 BUTTER(30+10G)',
    '20-20 CASHEW (25G+10G)', '20-20 CASHEW (50+20G)', '20-20 CASHEW(200G)',
]

# ── HTML (entire frontend embedded) ──────────────────────────────────────────
HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>20-20 Snacks · Business Portal</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500&display=swap" rel="stylesheet"/>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
/* ── TOKENS ─────────────────────────────────────────── */
:root {
  --bg:        #0D1117;
  --surface:   #161B22;
  --raised:    #21262D;
  --border:    #30363D;
  --accent:    #F7B731;
  --accent-lo: rgba(247,183,49,.12);
  --accent-hi: #FFD166;
  --text:      #E6EDF3;
  --muted:     #8B949E;
  --danger:    #F85149;
  --success:   #3FB950;
  --r:         10px;
  --r-sm:      6px;
  --sidebar-w: 240px;
  --trans:     .2s ease;
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: 'Inter', sans-serif;
  background: var(--bg);
  color: var(--text);
  min-height: 100vh;
  overflow-x: hidden;
}

/* ── LOGIN ──────────────────────────────────────────── */
#login-screen {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: radial-gradient(ellipse 80% 60% at 50% 0%, rgba(247,183,49,.08) 0%, transparent 70%), var(--bg);
}

.login-card {
  width: 380px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 40px 36px;
  box-shadow: 0 24px 64px rgba(0,0,0,.5);
}

.login-logo {
  text-align: center;
  margin-bottom: 32px;
}

.login-logo .brand {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 28px;
  font-weight: 700;
  color: var(--accent);
  letter-spacing: -0.5px;
}

.login-logo .sub {
  font-size: 12px;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 2px;
  margin-top: 4px;
}

.login-card h2 {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 24px;
  color: var(--text);
}

.form-group { margin-bottom: 16px; }

.form-group label {
  display: block;
  font-size: 12px;
  font-weight: 500;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 6px;
}

.form-group input, .form-group select {
  width: 100%;
  background: var(--raised);
  border: 1px solid var(--border);
  border-radius: var(--r-sm);
  padding: 10px 14px;
  color: var(--text);
  font-family: 'Inter', sans-serif;
  font-size: 14px;
  outline: none;
  transition: border-color var(--trans);
}

.form-group input:focus, .form-group select:focus {
  border-color: var(--accent);
}

.btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 18px;
  border-radius: var(--r-sm);
  font-family: 'Inter', sans-serif;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  border: none;
  transition: all var(--trans);
}

.btn-primary {
  background: var(--accent);
  color: #0D1117;
  width: 100%;
  justify-content: center;
  padding: 12px;
  font-size: 15px;
  font-weight: 600;
  margin-top: 8px;
}

.btn-primary:hover { background: var(--accent-hi); transform: translateY(-1px); }

.btn-ghost {
  background: transparent;
  color: var(--muted);
  border: 1px solid var(--border);
}

.btn-ghost:hover { color: var(--text); border-color: var(--muted); }

.btn-danger { background: rgba(248,81,73,.15); color: var(--danger); border: 1px solid rgba(248,81,73,.3); }
.btn-danger:hover { background: rgba(248,81,73,.25); }

.btn-success { background: rgba(63,185,80,.15); color: var(--success); border: 1px solid rgba(63,185,80,.3); }
.btn-success:hover { background: rgba(63,185,80,.25); }

.error-msg {
  color: var(--danger);
  font-size: 13px;
  margin-top: 8px;
  text-align: center;
  min-height: 18px;
}

/* ── APP SHELL ──────────────────────────────────────── */
#app {
  display: none;
  min-height: 100vh;
}

/* SIDEBAR */
.sidebar {
  position: fixed;
  top: 0; left: 0;
  width: var(--sidebar-w);
  height: 100vh;
  background: var(--surface);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  z-index: 100;
}

.sidebar-header {
  padding: 24px 20px 20px;
  border-bottom: 1px solid var(--border);
}

.sidebar-brand {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 20px;
  font-weight: 700;
  color: var(--accent);
}

.sidebar-role {
  font-size: 11px;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 1.5px;
  margin-top: 4px;
}

.sidebar-nav {
  flex: 1;
  padding: 16px 12px;
  overflow-y: auto;
}

.nav-section {
  margin-bottom: 24px;
}

.nav-section-label {
  font-size: 10px;
  font-weight: 600;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 2px;
  padding: 0 8px;
  margin-bottom: 6px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 12px;
  border-radius: var(--r-sm);
  cursor: pointer;
  color: var(--muted);
  font-size: 14px;
  font-weight: 500;
  transition: all var(--trans);
  border: 1px solid transparent;
  margin-bottom: 2px;
  position: relative;
}

.nav-item:hover { color: var(--text); background: var(--raised); }

.nav-item.active {
  color: var(--accent);
  background: var(--accent-lo);
  border-color: rgba(247,183,49,.2);
}

.nav-item.active::before {
  content: '';
  position: absolute;
  left: -12px; top: 50%;
  transform: translateY(-50%);
  width: 3px; height: 20px;
  background: var(--accent);
  border-radius: 0 3px 3px 0;
}

.nav-icon { font-size: 16px; }

.sidebar-footer {
  padding: 16px 12px;
  border-top: 1px solid var(--border);
}

/* MAIN */
.main {
  margin-left: var(--sidebar-w);
  min-height: 100vh;
}

.topbar {
  padding: 20px 32px;
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--surface);
  position: sticky;
  top: 0;
  z-index: 50;
}

.page-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 20px;
  font-weight: 600;
}

.page-subtitle { font-size: 13px; color: var(--muted); margin-top: 2px; }

.content {
  padding: 28px 32px;
}

/* VIEWS */
.view { display: none; animation: fadeIn .25s ease; }
.view.active { display: block; }

@keyframes fadeIn { from { opacity:0; transform: translateY(8px); } to { opacity:1; transform:none; } }

/* CARDS */
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--r);
  padding: 24px;
  margin-bottom: 20px;
}

.card-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 15px;
  font-weight: 600;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

/* TABLE */
.table-wrap { overflow-x: auto; border-radius: var(--r-sm); }

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

thead th {
  background: var(--raised);
  color: var(--muted);
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 1px;
  padding: 10px 14px;
  text-align: left;
}

tbody tr { border-top: 1px solid var(--border); transition: background var(--trans); }
tbody tr:hover { background: var(--raised); }
tbody td { padding: 11px 14px; color: var(--text); vertical-align: middle; }

/* BADGES */
.badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 99px;
  font-size: 12px;
  font-weight: 500;
  white-space: nowrap;
}

.badge-gold  { background: var(--accent-lo); color: var(--accent); border: 1px solid rgba(247,183,49,.25); }
.badge-green { background: rgba(63,185,80,.12); color: var(--success); border: 1px solid rgba(63,185,80,.25); }
.badge-red   { background: rgba(248,81,73,.12); color: var(--danger); border: 1px solid rgba(248,81,73,.25); }
.badge-blue  { background: rgba(88,166,255,.12); color: #58A6FF; border: 1px solid rgba(88,166,255,.25); }

/* ITEM PILLS */
.item-pills { display: flex; flex-wrap: wrap; gap: 4px; }
.item-pill {
  background: var(--raised);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 3px 8px;
  font-size: 12px;
  color: var(--text);
  white-space: nowrap;
}

/* GRID */
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }

/* STAT CARDS */
.stat-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--r);
  padding: 20px 24px;
}

.stat-label { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px; }
.stat-value { font-family: 'Space Grotesk', sans-serif; font-size: 32px; font-weight: 700; color: var(--accent); }
.stat-sub   { font-size: 12px; color: var(--muted); margin-top: 4px; }

/* FORM INLINE */
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.form-row-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px; }

/* PRODUCT SELECTOR */
.product-selector {
  background: var(--raised);
  border: 1px solid var(--border);
  border-radius: var(--r-sm);
  overflow: hidden;
}

.product-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  border-bottom: 1px solid var(--border);
  transition: background var(--trans);
}

.product-row:last-child { border-bottom: none; }
.product-row:hover { background: rgba(255,255,255,.03); }

.product-name { font-size: 14px; }

.qty-control {
  display: flex;
  align-items: center;
  gap: 10px;
}

.qty-btn {
  width: 28px; height: 28px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  color: var(--text);
  cursor: pointer;
  font-size: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--trans);
}

.qty-btn:hover { border-color: var(--accent); color: var(--accent); }

.qty-val {
  width: 32px;
  text-align: center;
  font-family: 'Space Grotesk', sans-serif;
  font-size: 15px;
  font-weight: 600;
}

/* SEARCH BAR */
.search-bar {
  position: relative;
  margin-bottom: 16px;
}

.search-bar input {
  width: 100%;
  background: var(--raised);
  border: 1px solid var(--border);
  border-radius: var(--r-sm);
  padding: 9px 14px 9px 36px;
  color: var(--text);
  font-size: 14px;
  outline: none;
  transition: border-color var(--trans);
}

.search-bar input:focus { border-color: var(--accent); }
.search-bar .search-icon {
  position: absolute;
  left: 11px; top: 50%;
  transform: translateY(-50%);
  color: var(--muted);
  font-size: 16px;
}

/* NOTIFICATION */
.toast {
  position: fixed;
  bottom: 24px; right: 24px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--r);
  padding: 14px 18px;
  font-size: 14px;
  box-shadow: 0 8px 32px rgba(0,0,0,.4);
  z-index: 9999;
  transform: translateY(80px);
  opacity: 0;
  transition: all .3s ease;
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 260px;
}

.toast.show { transform: translateY(0); opacity: 1; }
.toast.success { border-color: rgba(63,185,80,.4); }
.toast.error   { border-color: rgba(248,81,73,.4); }

/* MODAL */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,.6);
  backdrop-filter: blur(4px);
  z-index: 500;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  pointer-events: none;
  transition: opacity var(--trans);
}

.modal-overlay.open { opacity: 1; pointer-events: all; }

.modal {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 28px;
  width: 480px;
  max-width: 95vw;
  max-height: 90vh;
  overflow-y: auto;
  transform: scale(.95);
  transition: transform var(--trans);
}

.modal-overlay.open .modal { transform: scale(1); }

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.modal-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 18px;
  font-weight: 600;
}

.modal-close {
  background: none;
  border: none;
  color: var(--muted);
  font-size: 22px;
  cursor: pointer;
  line-height: 1;
  transition: color var(--trans);
}

.modal-close:hover { color: var(--text); }

.modal-footer {
  display: flex;
  gap: 10px;
  margin-top: 20px;
  justify-content: flex-end;
}

/* CHART */
.chart-wrap {
  position: relative;
  height: 300px;
}

/* EMPTY STATE */
.empty-state {
  text-align: center;
  padding: 48px 24px;
  color: var(--muted);
}

.empty-state .icon { font-size: 40px; margin-bottom: 12px; }
.empty-state p { font-size: 14px; }

/* ── SCROLLBAR ──────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

/* ── RESPONSIVE ─────────────────────────────────────── */
@media (max-width: 768px) {
  .sidebar { transform: translateX(-100%); }
  .main { margin-left: 0; }
  .grid-2, .grid-3 { grid-template-columns: 1fr; }
  .form-row, .form-row-3 { grid-template-columns: 1fr; }
}
</style>
</head>
<body>

<!-- ── LOGIN ─────────────────────────────────────────── -->
<div id="login-screen">
  <div class="login-card">
    <div class="login-logo">
      <div class="brand">20-20 Snacks</div>
      <div class="sub">Business Portal</div>
    </div>
    <h2>Sign In</h2>
    <div class="form-group">
      <label>User ID</label>
      <input type="text" id="login-user" placeholder="admin / worker" autocomplete="username"/>
    </div>
    <div class="form-group">
      <label>Password</label>
      <input type="password" id="login-pass" placeholder="••••••••" autocomplete="current-password"/>
    </div>
    <button class="btn btn-primary" onclick="doLogin()">Sign In →</button>
    <div class="error-msg" id="login-error"></div>
  </div>
</div>

<!-- ── APP ───────────────────────────────────────────── -->
<div id="app">

  <!-- SIDEBAR -->
  <nav class="sidebar">
    <div class="sidebar-header">
      <div class="sidebar-brand">20-20 Snacks</div>
      <div class="sidebar-role" id="sidebar-role">Worker</div>
    </div>

    <div class="sidebar-nav">
      <div class="nav-section" id="nav-worker">
        <div class="nav-section-label">Orders</div>
        <div class="nav-item active" onclick="showView('create-order')">
          <span class="nav-icon">＋</span> Create Order
        </div>
        <div class="nav-item" onclick="showView('my-orders')">
          <span class="nav-icon">📋</span> View Orders
        </div>
        <div class="nav-item" onclick="showView('edit-order')">
          <span class="nav-icon">✏️</span> Edit Order
        </div>
      </div>

      <div class="nav-section admin-only" id="nav-admin" style="display:none">
        <div class="nav-section-label">Management</div>
        <div class="nav-item" onclick="showView('all-shops')">
          <span class="nav-icon">🏪</span> All Shops
        </div>
        <div class="nav-item" onclick="showView('all-orders')">
          <span class="nav-icon">📦</span> All Orders
        </div>
        <div class="nav-item" onclick="showView('edit-order-admin')">
          <span class="nav-icon">🔧</span> Manage Orders
        </div>
        <div class="nav-section-label" style="margin-top:16px">Analytics</div>
        <div class="nav-item" onclick="showView('analytics')">
          <span class="nav-icon">📊</span> Analytics
        </div>
        <div class="nav-section-label" style="margin-top:16px">Catalogue</div>
        <div class="nav-item" onclick="showView('products')">
          <span class="nav-icon">🥜</span> Products
        </div>
      </div>
    </div>

    <div class="sidebar-footer">
      <button class="btn btn-ghost" style="width:100%" onclick="doLogout()">⏻ Sign Out</button>
    </div>
  </nav>

  <!-- MAIN -->
  <div class="main">
    <div class="topbar">
      <div>
        <div class="page-title" id="page-title">Create Order</div>
        <div class="page-subtitle" id="page-subtitle">Add a new order for a registered shop</div>
      </div>
      <div style="color:var(--muted);font-size:13px" id="topbar-date"></div>
    </div>

    <div class="content">

      <!-- ── CREATE ORDER ─────────────────────── -->
      <div class="view active" id="view-create-order">
        <div class="card">
          <div class="card-title">🏪 Shop Verification</div>
          <div class="form-row" style="margin-bottom:14px">
            <div class="form-group" style="margin:0">
              <label>Shop ID</label>
              <input type="number" id="co-shop-id" placeholder="Enter shop ID"/>
            </div>
            <div style="display:flex;align-items:flex-end;gap:8px">
              <button class="btn btn-ghost" onclick="verifyShop()">Verify Shop</button>
              <button class="btn btn-success" onclick="openModal('new-shop-modal')">+ New Shop</button>
            </div>
          </div>
          <div id="co-shop-info" style="display:none" class="badge badge-green" style="margin-top:8px"></div>
        </div>

        <div class="card" id="co-products-card" style="display:none">
          <div class="card-title">🥜 Select Products</div>
          <div class="product-selector" id="co-product-list"></div>
          <button class="btn btn-primary" style="margin-top:16px;width:auto;padding:10px 24px" onclick="submitOrder()">
            Place Order →
          </button>
        </div>
      </div>

      <!-- ── MY ORDERS (WORKER) ───────────────── -->
      <div class="view" id="view-my-orders">
        <div class="card">
          <div class="card-title">🔍 Search Orders</div>
          <div class="form-row">
            <div class="form-group" style="margin:0">
              <label>Shop ID</label>
              <input type="number" id="mo-shop-id" placeholder="Enter shop ID"/>
            </div>
            <div style="display:flex;align-items:flex-end">
              <button class="btn btn-ghost" onclick="loadMyOrders()">Search</button>
            </div>
          </div>
        </div>
        <div class="card">
          <div class="card-title">📋 Order History</div>
          <div id="my-orders-table"><div class="empty-state"><div class="icon">📭</div><p>Enter a shop ID to see orders</p></div></div>
        </div>
      </div>

      <!-- ── EDIT ORDER (WORKER) ──────────────── -->
      <div class="view" id="view-edit-order">
        <div class="card">
          <div class="card-title">✏️ Edit Latest Order</div>
          <p style="font-size:13px;color:var(--muted);margin-bottom:14px">You can only edit the most recent order for a shop.</p>
          <div class="form-row">
            <div class="form-group" style="margin:0">
              <label>Shop ID</label>
              <input type="number" id="eo-shop-id" placeholder="Enter shop ID"/>
            </div>
            <div style="display:flex;align-items:flex-end">
              <button class="btn btn-ghost" onclick="loadOrderForEdit('worker')">Load Order</button>
            </div>
          </div>
        </div>
        <div class="card" id="eo-products-card" style="display:none">
          <div class="card-title">🥜 Update Products</div>
          <div class="product-selector" id="eo-product-list"></div>
          <button class="btn btn-primary" style="margin-top:16px;width:auto;padding:10px 24px" onclick="saveEditedOrder('worker')">
            Save Changes →
          </button>
        </div>
      </div>

      <!-- ── ALL SHOPS (ADMIN) ────────────────── -->
      <div class="view" id="view-all-shops">
        <div class="card">
          <div class="card-title">🏪 Registered Shops</div>
          <div class="search-bar">
            <span class="search-icon">🔍</span>
            <input type="text" placeholder="Search shops…" oninput="filterShops(this.value)"/>
          </div>
          <div class="table-wrap">
            <table>
              <thead><tr><th>ID</th><th>Shop Name</th><th>Area</th><th>Contact</th><th>WhatsApp</th><th>Actions</th></tr></thead>
              <tbody id="shops-tbody"></tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- ── ALL ORDERS (ADMIN) ───────────────── -->
      <div class="view" id="view-all-orders">
        <div class="card">
          <div class="card-title">📦 All Orders</div>
          <div class="search-bar">
            <span class="search-icon">🔍</span>
            <input type="text" placeholder="Search by area or ID…" oninput="filterOrders(this.value)"/>
          </div>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Shop ID</th><th>Area</th><th>Date</th><th>Items</th><th>Actions</th></tr></thead>
              <tbody id="orders-tbody"></tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- ── MANAGE ORDERS (ADMIN) ────────────── -->
      <div class="view" id="view-edit-order-admin">
        <div class="grid-2">
          <div class="card">
            <div class="card-title">🔧 Edit Shop Details</div>
            <div class="form-group"><label>Shop ID</label><input type="number" id="admin-edit-shop-id" placeholder="Shop ID"/></div>
            <div class="form-group"><label>New Area</label><input type="text" id="admin-edit-area" placeholder="Area"/></div>
            <div class="form-group"><label>New Shop Name</label><input type="text" id="admin-edit-name" placeholder="Shop name"/></div>
            <div class="form-group"><label>New Contact</label><input type="text" id="admin-edit-cont" placeholder="Phone number"/></div>
            <div class="form-group"><label>New WhatsApp</label><input type="text" id="admin-edit-wp" placeholder="WhatsApp number"/></div>
            <button class="btn btn-primary" style="width:auto;padding:10px 20px" onclick="adminEditShop()">Update Shop</button>
          </div>

          <div class="card">
            <div class="card-title">✏️ Edit Order Items</div>
            <div class="form-group"><label>Shop ID</label><input type="number" id="admin-eo-shop-id" placeholder="Shop ID"/></div>
            <div class="form-group">
              <label>Order Date</label>
              <input type="date" id="admin-eo-date"/>
            </div>
            <button class="btn btn-ghost" style="margin-bottom:14px" onclick="loadOrderForEdit('admin')">Load Order</button>
            <div id="admin-eo-products" style="display:none">
              <div class="product-selector" id="admin-eo-product-list"></div>
              <button class="btn btn-primary" style="margin-top:14px;width:auto;padding:10px 20px" onclick="saveEditedOrder('admin')">Save Changes →</button>
            </div>
          </div>
        </div>

        <div class="grid-2">
          <div class="card">
            <div class="card-title" style="color:var(--danger)">🗑️ Delete Shop</div>
            <div class="form-group"><label>Shop ID</label><input type="number" id="del-shop-id" placeholder="Shop ID"/></div>
            <button class="btn btn-danger" onclick="deleteShop()">Delete Shop</button>
          </div>
          <div class="card">
            <div class="card-title" style="color:var(--danger)">🗑️ Delete Order</div>
            <div class="form-group"><label>Shop ID</label><input type="number" id="del-order-id" placeholder="Shop ID"/></div>
            <div class="form-group"><label>Order Date</label><input type="date" id="del-order-date"/></div>
            <button class="btn btn-danger" onclick="deleteOrder()">Delete Order</button>
          </div>
        </div>
      </div>

      <!-- ── ANALYTICS (ADMIN) ────────────────── -->
      <div class="view" id="view-analytics">
        <div class="grid-3" id="stat-cards" style="margin-bottom:20px"></div>

        <div class="grid-2">
          <div class="card">
            <div class="card-title">📍 Orders by Shop</div>
            <div class="form-group"><label>Shop ID</label><input type="number" id="an-shop-id" placeholder="Shop ID"/></div>
            <div class="form-row">
              <div class="form-group" style="margin:0"><label>Start Date</label><input type="date" id="an-shop-start"/></div>
              <div class="form-group" style="margin:0"><label>End Date</label><input type="date" id="an-shop-end"/></div>
            </div>
            <button class="btn btn-ghost" style="margin-top:12px" onclick="analyticsByShop()">Run Report</button>
            <div id="an-shop-result" style="margin-top:14px"></div>
          </div>

          <div class="card">
            <div class="card-title">🗺️ Orders by Area</div>
            <div class="form-group"><label>Area</label><input type="text" id="an-area" placeholder="Area name"/></div>
            <div class="form-row">
              <div class="form-group" style="margin:0"><label>Start Date</label><input type="date" id="an-area-start"/></div>
              <div class="form-group" style="margin:0"><label>End Date</label><input type="date" id="an-area-end"/></div>
            </div>
            <button class="btn btn-ghost" style="margin-top:12px" onclick="analyticsByArea()">Run Report</button>
            <div id="an-area-result" style="margin-top:14px"></div>
          </div>
        </div>

        <div class="card">
          <div class="card-title">📊 Product Demand Report</div>
          <div class="form-row" style="margin-bottom:14px">
            <div class="form-group" style="margin:0"><label>Start Date</label><input type="date" id="an-dem-start"/></div>
            <div class="form-group" style="margin:0"><label>End Date</label><input type="date" id="an-dem-end"/></div>
            <div style="display:flex;align-items:flex-end"><button class="btn btn-ghost" onclick="analyticsDemand()">Generate Chart</button></div>
          </div>
          <div class="chart-wrap"><canvas id="demand-chart"></canvas></div>
        </div>
      </div>

      <!-- ── PRODUCTS (ADMIN) ─────────────────── -->
      <div class="view" id="view-products">
        <div class="card">
          <div class="card-title">➕ Add Product</div>
          <div style="display:flex;gap:10px">
            <div class="form-group" style="flex:1;margin:0">
              <input type="text" id="new-product-name" placeholder="Enter product name…"/>
            </div>
            <button class="btn btn-success" onclick="addProduct()">Add</button>
          </div>
        </div>
        <div class="card">
          <div class="card-title">🥜 Product Catalogue</div>
          <div id="product-list-admin"></div>
        </div>
      </div>

    </div><!-- /content -->
  </div><!-- /main -->
</div><!-- /app -->

<!-- ── MODALS ─────────────────────────────────────────── -->
<div class="modal-overlay" id="new-shop-modal">
  <div class="modal">
    <div class="modal-header">
      <div class="modal-title">Register New Shop</div>
      <button class="modal-close" onclick="closeModal('new-shop-modal')">✕</button>
    </div>
    <div class="form-group"><label>Shop ID</label><input type="number" id="ns-id" placeholder="Unique ID"/></div>
    <div class="form-group"><label>Area</label><input type="text" id="ns-area" placeholder="Area"/></div>
    <div class="form-group"><label>Shop Name</label><input type="text" id="ns-name" placeholder="Shop name"/></div>
    <div class="form-group"><label>Contact Number</label><input type="tel" id="ns-cont" placeholder="Phone"/></div>
    <div class="form-group"><label>WhatsApp Number</label><input type="tel" id="ns-wp" placeholder="WhatsApp"/></div>
    <div class="modal-footer">
      <button class="btn btn-ghost" onclick="closeModal('new-shop-modal')">Cancel</button>
      <button class="btn btn-primary" style="width:auto" onclick="registerShop()">Register →</button>
    </div>
  </div>
</div>

<!-- ── TOAST ──────────────────────────────────────────── -->
<div class="toast" id="toast">
  <span id="toast-icon">✓</span>
  <span id="toast-msg">Done</span>
</div>

<script>
// ── STATE ──────────────────────────────────────────────
let role = null;
let products = [];
let allShops = [];
let allOrders = [];
let demandChart = null;

// ── API HELPERS ────────────────────────────────────────
async function api(method, path, body) {
  const opts = { method, headers: { 'Content-Type': 'application/json' } };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch('/api' + path, opts);
  return res.json();
}

// ── AUTH ───────────────────────────────────────────────
async function doLogin() {
  const user = document.getElementById('login-user').value.trim();
  const pass = document.getElementById('login-pass').value;
  const err  = document.getElementById('login-error');
  err.textContent = '';
  const data = await api('POST', '/login', { user_id: user, password: pass });
  if (data.ok) {
    role = data.role;
    document.getElementById('login-screen').style.display = 'none';
    document.getElementById('app').style.display = 'flex';
    initApp();
  } else {
    err.textContent = data.error || 'Invalid credentials';
  }
}

async function doLogout() {
  await api('POST', '/logout');
  location.reload();
}

document.getElementById('login-pass').addEventListener('keydown', e => {
  if (e.key === 'Enter') doLogin();
});

// ── INIT ───────────────────────────────────────────────
async function initApp() {
  document.getElementById('sidebar-role').textContent = role === 'admin' ? '⚙️ Administrator' : '👷 Worker';
  document.getElementById('topbar-date').textContent = new Date().toLocaleDateString('en-IN', {weekday:'long',year:'numeric',month:'long',day:'numeric'});

  if (role === 'admin') {
    document.getElementById('nav-admin').style.display = 'block';
    // set default date inputs
    const today = new Date().toISOString().slice(0,10);
    const ago30 = new Date(Date.now() - 30*86400000).toISOString().slice(0,10);
    ['an-shop-start','an-shop-end','an-area-start','an-area-end','an-dem-start','an-dem-end'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.value = id.includes('start') ? ago30 : today;
    });
  }

  products = await api('GET', '/products');
  if (role === 'admin') {
    allShops  = await api('GET', '/shops');
    allOrders = await api('GET', '/orders');
    renderShops();
    renderOrders();
    renderAdminProducts();
    renderStatCards();
    showView(role === 'admin' ? 'all-shops' : 'create-order');
  } else {
    showView('create-order');
  }
}

// ── NAVIGATION ─────────────────────────────────────────
const VIEW_META = {
  'create-order':    { title: 'Create Order',        sub: 'Add a new order for a registered shop' },
  'my-orders':       { title: 'View Orders',         sub: 'Search order history by shop ID' },
  'edit-order':      { title: 'Edit Order',          sub: 'Modify the most recent order for a shop' },
  'all-shops':       { title: 'All Shops',           sub: 'View and manage registered partner shops' },
  'all-orders':      { title: 'All Orders',          sub: 'Full order history across all shops' },
  'edit-order-admin':{ title: 'Manage Orders',       sub: 'Edit, update, or delete shops and orders' },
  'analytics':       { title: 'Analytics',           sub: 'Sales reports and product demand insights' },
  'products':        { title: 'Product Catalogue',   sub: 'Add or remove products from the system' },
};

function showView(id) {
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.getElementById('view-' + id)?.classList.add('active');
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => {
    if (n.getAttribute('onclick')?.includes(id)) n.classList.add('active');
  });
  const meta = VIEW_META[id] || {};
  document.getElementById('page-title').textContent    = meta.title || '';
  document.getElementById('page-subtitle').textContent = meta.sub   || '';

  if (id === 'create-order') renderProductSelector('co-product-list', []);
  if (id === 'edit-order')   { document.getElementById('eo-products-card').style.display='none'; }
}

// ── TOAST ──────────────────────────────────────────────
function toast(msg, type='success') {
  const el  = document.getElementById('toast');
  const ico = document.getElementById('toast-icon');
  const txt = document.getElementById('toast-msg');
  el.className = 'toast ' + type;
  ico.textContent = type === 'success' ? '✓' : '✕';
  txt.textContent = msg;
  el.classList.add('show');
  setTimeout(() => el.classList.remove('show'), 3000);
}

// ── MODALS ─────────────────────────────────────────────
function openModal(id)  { document.getElementById(id).classList.add('open'); }
function closeModal(id) { document.getElementById(id).classList.remove('open'); }

// ── PRODUCT SELECTOR RENDERER ──────────────────────────
function renderProductSelector(containerId, preQty=[]) {
  const c = document.getElementById(containerId);
  c.innerHTML = products.map((p, i) => `
    <div class="product-row">
      <span class="product-name">${p}</span>
      <div class="qty-control">
        <button class="qty-btn" onclick="changeQty('${containerId}',${i},-1)">−</button>
        <span class="qty-val" id="${containerId}-qty-${i}">${preQty[i]||0}</span>
        <button class="qty-btn" onclick="changeQty('${containerId}',${i},1)">+</button>
      </div>
    </div>
  `).join('');
}

function changeQty(container, idx, delta) {
  const el  = document.getElementById(`${container}-qty-${idx}`);
  const val = Math.max(0, parseInt(el.textContent) + delta);
  el.textContent = val;
  el.style.color = val > 0 ? 'var(--accent)' : 'var(--text)';
}

function getSelectedItems(containerId) {
  return products.map((p, i) => {
    const q = parseInt(document.getElementById(`${containerId}-qty-${i}`)?.textContent || 0);
    return q > 0 ? { name: p, qty: q } : null;
  }).filter(Boolean);
}

// ── CREATE ORDER ───────────────────────────────────────
let verifiedShopId = null;

async function verifyShop() {
  const id  = parseInt(document.getElementById('co-shop-id').value);
  if (!id) return toast('Enter a shop ID', 'error');
  const shops = await api('GET', '/shops');
  const shop  = shops.find(s => s.id === id);
  if (shop) {
    verifiedShopId = id;
    const info = document.getElementById('co-shop-info');
    info.style.display = 'inline-block';
    info.textContent = `✓ ${shop.shop_name} — ${shop.area}`;
    document.getElementById('co-products-card').style.display = 'block';
    renderProductSelector('co-product-list', []);
  } else {
    toast('Shop not found. Register as new shop.', 'error');
  }
}

async function submitOrder() {
  if (!verifiedShopId) return toast('Verify a shop first', 'error');
  const items = getSelectedItems('co-product-list');
  if (!items.length) return toast('Select at least one product', 'error');
  const r = await api('POST', '/orders', { id: verifiedShopId, items });
  if (r.ok) {
    toast('Order placed successfully!');
    renderProductSelector('co-product-list', []);
    document.getElementById('co-shop-id').value = '';
    document.getElementById('co-shop-info').style.display = 'none';
    document.getElementById('co-products-card').style.display = 'none';
    verifiedShopId = null;
    allOrders = await api('GET', '/orders');
  }
}

// ── MY ORDERS ──────────────────────────────────────────
async function loadMyOrders() {
  const id = parseInt(document.getElementById('mo-shop-id').value);
  if (!id) return toast('Enter a shop ID', 'error');
  const data = await api('GET', `/orders?id=${id}`);
  const tbody = document.getElementById('my-orders-table');
  if (!data.length) {
    tbody.innerHTML = '<div class="empty-state"><div class="icon">📭</div><p>No orders found</p></div>';
    return;
  }
  tbody.innerHTML = `
    <div class="table-wrap"><table>
      <thead><tr><th>Shop ID</th><th>Area</th><th>Date</th><th>Items</th></tr></thead>
      <tbody>${data.map(o => `
        <tr>
          <td><span class="badge badge-blue">#${o.id}</span></td>
          <td>${o.area}</td>
          <td>${o.date}</td>
          <td><div class="item-pills">${parseItemPills(o.item)}</div></td>
        </tr>`).join('')}
      </tbody>
    </table></div>`;
}

function parseItemPills(itemStr) {
  if (!itemStr) return '<span class="badge badge-red">Empty</span>';
  return itemStr.split(',').filter(Boolean).map(p => {
    const parts = p.rsplit ? p.rsplit('-',1) : p.split('-');
    return `<span class="item-pill">${parts[0]} <b>×${parts[parts.length-1]}</b></span>`;
  }).join('');
}

// polyfill rsplit
String.prototype.rsplit = function(sep, maxsplit) {
  const split = this.split(sep);
  return maxsplit ? [split.slice(0, -maxsplit).join(sep)].concat(split.slice(-maxsplit)) : split;
};

// ── EDIT ORDER (WORKER) ────────────────────────────────
let editTargetDate = null, editTargetId = null, editMode = null;

async function loadOrderForEdit(mode) {
  editMode = mode;
  let id, dateVal;
  if (mode === 'worker') {
    id = parseInt(document.getElementById('eo-shop-id').value);
    if (!id) return toast('Enter a shop ID', 'error');
    const data = await api('GET', `/orders?id=${id}`);
    if (!data.length) return toast('No orders found for this shop', 'error');
    data.sort((a,b) => b.date.localeCompare(a.date));
    dateVal = data[0].date;
    const preQty = parseItemsToQty(data[0].item);
    editTargetId   = id;
    editTargetDate = dateVal;
    renderProductSelector('eo-product-list', preQty);
    document.getElementById('eo-products-card').style.display = 'block';
  } else {
    id      = parseInt(document.getElementById('admin-eo-shop-id').value);
    dateVal = document.getElementById('admin-eo-date').value;
    if (!id || !dateVal) return toast('Enter shop ID and date', 'error');
    const data = await api('GET', `/orders?id=${id}`);
    const order = data.find(o => o.date === dateVal);
    if (!order) return toast('Order not found', 'error');
    const preQty = parseItemsToQty(order.item);
    editTargetId   = id;
    editTargetDate = dateVal;
    renderProductSelector('admin-eo-product-list', preQty);
    document.getElementById('admin-eo-products').style.display = 'block';
  }
}

function parseItemsToQty(itemStr) {
  const qty = new Array(products.length).fill(0);
  if (!itemStr) return qty;
  itemStr.split(',').filter(Boolean).forEach(part => {
    const pcs = part.rsplit('-', 1);
    const idx = products.indexOf(pcs[0]);
    if (idx >= 0) qty[idx] = parseInt(pcs[1]) || 0;
  });
  return qty;
}

async function saveEditedOrder(mode) {
  const containerId = mode === 'worker' ? 'eo-product-list' : 'admin-eo-product-list';
  const items = getSelectedItems(containerId);
  if (!items.length) return toast('Select at least one product', 'error');
  const r = await api('PUT', `/orders/${editTargetId}`, { date: editTargetDate, items });
  if (r.ok) {
    toast('Order updated!');
    allOrders = await api('GET', '/orders');
    renderOrders();
  } else {
    toast(r.error || 'Error updating order', 'error');
  }
}

// ── ALL SHOPS ──────────────────────────────────────────
function renderShops(filter='') {
  const data = filter ? allShops.filter(s =>
    s.shop_name.toLowerCase().includes(filter) ||
    s.area.toLowerCase().includes(filter) ||
    String(s.id).includes(filter)
  ) : allShops;
  const tbody = document.getElementById('shops-tbody');
  if (!data.length) { tbody.innerHTML = '<tr><td colspan="6"><div class="empty-state"><div class="icon">🏪</div><p>No shops found</p></div></td></tr>'; return; }
  tbody.innerHTML = data.map(s => `
    <tr>
      <td><span class="badge badge-blue">#${s.id}</span></td>
      <td><b>${s.shop_name}</b></td>
      <td>${s.area}</td>
      <td>${s.cont_num}</td>
      <td>${s.what_num}</td>
      <td>
        <button class="btn btn-danger" style="padding:5px 10px;font-size:12px" onclick="quickDeleteShop(${s.id})">Delete</button>
      </td>
    </tr>`).join('');
}

function filterShops(v) { renderShops(v.toLowerCase()); }

async function quickDeleteShop(id) {
  if (!confirm(`Delete shop #${id}?`)) return;
  await api('DELETE', `/shops/${id}`);
  allShops = await api('GET', '/shops');
  renderShops();
  toast('Shop deleted');
}

// ── ALL ORDERS ─────────────────────────────────────────
function renderOrders(filter='') {
  const data = filter ? allOrders.filter(o =>
    o.area.toLowerCase().includes(filter) ||
    String(o.id).includes(filter)
  ) : allOrders;
  const tbody = document.getElementById('orders-tbody');
  if (!data.length) { tbody.innerHTML = '<tr><td colspan="5"><div class="empty-state"><div class="icon">📦</div><p>No orders found</p></div></td></tr>'; return; }
  const sorted = [...data].sort((a,b) => b.date.localeCompare(a.date));
  tbody.innerHTML = sorted.map(o => `
    <tr>
      <td><span class="badge badge-blue">#${o.id}</span></td>
      <td>${o.area}</td>
      <td>${o.date}</td>
      <td><div class="item-pills">${parseItemPills(o.item)}</div></td>
      <td>
        <button class="btn btn-danger" style="padding:5px 10px;font-size:12px" onclick="quickDeleteOrder(${o.id},'${o.date}')">Delete</button>
      </td>
    </tr>`).join('');
}

function filterOrders(v) { renderOrders(v.toLowerCase()); }

async function quickDeleteOrder(id, date) {
  if (!confirm(`Delete order #${id} on ${date}?`)) return;
  await api('DELETE', `/orders/${id}/${date}`);
  allOrders = await api('GET', '/orders');
  renderOrders();
  toast('Order deleted');
}

// ── ADMIN MANAGE ORDERS ────────────────────────────────
async function adminEditShop() {
  const id   = parseInt(document.getElementById('admin-edit-shop-id').value);
  const area = document.getElementById('admin-edit-area').value.trim();
  const name = document.getElementById('admin-edit-name').value.trim();
  const cont = document.getElementById('admin-edit-cont').value.trim();
  const wp   = document.getElementById('admin-edit-wp').value.trim();
  if (!id) return toast('Enter a shop ID', 'error');
  const payload = {};
  if (area) payload.area = area;
  if (name) payload.shop_name = name;
  if (cont) payload.cont_num = cont;
  if (wp)   payload.what_num = wp;
  const r = await api('PUT', `/shops/${id}`, payload);
  if (r.ok) {
    toast('Shop updated!');
    allShops = await api('GET', '/shops');
    renderShops();
  } else toast(r.error || 'Error', 'error');
}

async function deleteShop() {
  const id = parseInt(document.getElementById('del-shop-id').value);
  if (!id || !confirm(`Delete shop #${id}?`)) return;
  await api('DELETE', `/shops/${id}`);
  allShops = await api('GET', '/shops');
  renderShops();
  toast('Shop deleted');
}

async function deleteOrder() {
  const id   = parseInt(document.getElementById('del-order-id').value);
  const date = document.getElementById('del-order-date').value;
  if (!id || !date) return toast('Fill in shop ID and date', 'error');
  if (!confirm(`Delete order #${id} on ${date}?`)) return;
  await api('DELETE', `/orders/${id}/${date}`);
  allOrders = await api('GET', '/orders');
  renderOrders();
  toast('Order deleted');
}

// ── NEW SHOP MODAL ─────────────────────────────────────
async function registerShop() {
  const id   = parseInt(document.getElementById('ns-id').value);
  const area = document.getElementById('ns-area').value.trim();
  const name = document.getElementById('ns-name').value.trim();
  const cont = document.getElementById('ns-cont').value.trim();
  const wp   = document.getElementById('ns-wp').value.trim();
  if (!id||!area||!name||!cont||!wp) return toast('Fill all fields', 'error');
  const r = await api('POST', '/shops', { id, area, shop_name: name, cont_num: cont, what_num: wp });
  if (r.ok) {
    closeModal('new-shop-modal');
    toast('Shop registered!');
    ['ns-id','ns-area','ns-name','ns-cont','ns-wp'].forEach(i => document.getElementById(i).value='');
    allShops = await api('GET', '/shops');
    if (role==='admin') renderShops();
  } else toast(r.error||'Error', 'error');
}

// ── ANALYTICS ──────────────────────────────────────────
async function analyticsByShop() {
  const id    = document.getElementById('an-shop-id').value;
  const start = document.getElementById('an-shop-start').value;
  const end   = document.getElementById('an-shop-end').value;
  if (!id||!start||!end) return toast('Fill all fields', 'error');
  const data = await api('GET', `/analytics/orders-by-shop?id=${id}&start=${start}&end=${end}`);
  const el = document.getElementById('an-shop-result');
  if (!data.length) { el.innerHTML = '<div class="empty-state" style="padding:16px"><p>No orders in this range</p></div>'; return; }
  el.innerHTML = `<div class="table-wrap"><table>
    <thead><tr><th>Date</th><th>Items</th></tr></thead>
    <tbody>${data.map(o=>`<tr><td>${o.date}</td><td><div class="item-pills">${parseItemPills(o.item)}</div></td></tr>`).join('')}</tbody>
  </table></div>`;
}

async function analyticsByArea() {
  const area  = document.getElementById('an-area').value.trim();
  const start = document.getElementById('an-area-start').value;
  const end   = document.getElementById('an-area-end').value;
  if (!area||!start||!end) return toast('Fill all fields', 'error');
  const data = await api('GET', `/analytics/orders-by-area?area=${encodeURIComponent(area)}&start=${start}&end=${end}`);
  const el = document.getElementById('an-area-result');
  if (!data.length) { el.innerHTML = '<div class="empty-state" style="padding:16px"><p>No orders in this range</p></div>'; return; }
  el.innerHTML = `<div class="table-wrap"><table>
    <thead><tr><th>Shop ID</th><th>Date</th><th>Items</th></tr></thead>
    <tbody>${data.map(o=>`<tr><td>#${o.id}</td><td>${o.date}</td><td><div class="item-pills">${parseItemPills(o.item)}</div></td></tr>`).join('')}</tbody>
  </table></div>`;
}

async function analyticsDemand() {
  const start = document.getElementById('an-dem-start').value;
  const end   = document.getElementById('an-dem-end').value;
  if (!start||!end) return toast('Select date range', 'error');
  const demand = await api('GET', `/analytics/demand?start=${start}&end=${end}`);
  if (!Object.keys(demand).length) return toast('No data in this range', 'error');

  const labels = Object.keys(demand);
  const values = Object.values(demand);
  const colors = ['#F7B731','#FF6384','#36A2EB','#4BC0C0','#9966FF','#FF9F40'];

  if (demandChart) demandChart.destroy();
  const ctx = document.getElementById('demand-chart').getContext('2d');
  demandChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{ data: values, backgroundColor: colors.slice(0,labels.length), borderColor: '#161B22', borderWidth: 3 }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { color: '#E6EDF3', font: { family: 'Inter', size: 13 }, padding: 16 } },
        tooltip: {
          callbacks: {
            label: ctx => ` ${ctx.label}: ${ctx.raw} units (${Math.round(ctx.parsed/values.reduce((a,b)=>a+b,0)*100)}%)`
          }
        }
      }
    }
  });
}

function renderStatCards() {
  const totalShops  = allShops.length;
  const totalOrders = allOrders.length;
  const areas       = [...new Set(allShops.map(s => s.area))].length;
  document.getElementById('stat-cards').innerHTML = `
    <div class="stat-card"><div class="stat-label">Total Shops</div><div class="stat-value">${totalShops}</div><div class="stat-sub">Partner outlets</div></div>
    <div class="stat-card"><div class="stat-label">Total Orders</div><div class="stat-value">${totalOrders}</div><div class="stat-sub">All time</div></div>
    <div class="stat-card"><div class="stat-label">Areas Covered</div><div class="stat-value">${areas}</div><div class="stat-sub">Unique locations</div></div>
  `;
}

// ── PRODUCTS (ADMIN) ───────────────────────────────────
function renderAdminProducts() {
  const c = document.getElementById('product-list-admin');
  if (!products.length) { c.innerHTML = '<div class="empty-state"><div class="icon">🥜</div><p>No products yet</p></div>'; return; }
  c.innerHTML = `<div class="product-selector">${products.map((p,i) => `
    <div class="product-row">
      <span class="product-name">${p}</span>
      <button class="btn btn-danger" style="padding:5px 10px;font-size:12px" onclick="removeProduct(${i})">Remove</button>
    </div>`).join('')}</div>`;
}

async function addProduct() {
  const name = document.getElementById('new-product-name').value.trim();
  if (!name) return toast('Enter a product name', 'error');
  const r = await api('POST', '/products', { name });
  if (r.ok) {
    products = r.products;
    document.getElementById('new-product-name').value = '';
    renderAdminProducts();
    toast('Product added!');
  }
}

async function removeProduct(idx) {
  if (!confirm(`Remove "${products[idx]}"?`)) return;
  const r = await api('DELETE', `/products/${idx}`);
  if (r.ok) {
    products = r.products;
    renderAdminProducts();
    toast('Product removed');
  }
}
</script>
</body>
</html>
"""

# ── Auth helpers ──────────────────────────────────────────────────────────────
def require_role(*roles):
    def decorator(fn):
        from functools import wraps
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if session.get('role') not in roles:
                return jsonify({'error': 'Unauthorized'}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator

# ── Routes ────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return HTML

@app.route('/api/login', methods=['POST'])
def api_login():
    d = request.get_json()
    u, p = d.get('user_id',''), d.get('password','')
    if u == 'admin' and p == 'admin':
        session['role'] = 'admin'
        return jsonify({'ok': True, 'role': 'admin'})
    elif u == 'worker' and p == 'worker':
        session['role'] = 'worker'
        return jsonify({'ok': True, 'role': 'worker'})
    return jsonify({'ok': False, 'error': 'Invalid credentials'}), 401

@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'ok': True})

@app.route('/api/shops', methods=['GET'])
@require_role('admin','worker')
def get_shops():
    return jsonify(shops)

@app.route('/api/shops', methods=['POST'])
@require_role('admin','worker')
def add_shop():
    d = request.get_json()
    shops.append({'id': d['id'], 'area': d['area'], 'shop_name': d['shop_name'],
                  'cont_num': d['cont_num'], 'what_num': d['what_num']})
    return jsonify({'ok': True, 'shop': shops[-1]})

@app.route('/api/shops/<int:shop_id>', methods=['PUT'])
@require_role('admin')
def edit_shop(shop_id):
    d = request.get_json()
    for s in shops:
        if s['id'] == shop_id:
            for k in ['area','shop_name','cont_num','what_num']:
                if k in d: s[k] = d[k]
            return jsonify({'ok': True, 'shop': s})
    return jsonify({'error': 'Not found'}), 404

@app.route('/api/shops/<int:shop_id>', methods=['DELETE'])
@require_role('admin')
def delete_shop(shop_id):
    global shops
    shops = [s for s in shops if s['id'] != shop_id]
    return jsonify({'ok': True})

@app.route('/api/orders', methods=['GET'])
@require_role('admin','worker')
def get_orders():
    sid = request.args.get('id', type=int)
    return jsonify([o for o in orders if o['id']==sid] if sid else orders)

@app.route('/api/orders', methods=['POST'])
@require_role('admin','worker')
def create_order():
    d = request.get_json()
    shop = next((s for s in shops if s['id']==d['id']), None)
    if not shop: return jsonify({'error': 'Shop not found'}), 404
    item_str = ','.join(f"{i['name']}-{i['qty']}" for i in d.get('items',[])) + ','
    o = {'id': d['id'], 'area': shop['area'], 'date': str(date.today()), 'item': item_str}
    orders.append(o)
    return jsonify({'ok': True, 'order': o})

@app.route('/api/orders/<int:shop_id>', methods=['PUT'])
@require_role('admin','worker')
def edit_order(shop_id):
    d = request.get_json()
    tdate = d.get('date', str(date.today()))
    item_str = ','.join(f"{i['name']}-{i['qty']}" for i in d.get('items',[])) + ','
    for o in orders:
        if o['id']==shop_id and o['date']==tdate:
            o['item'] = item_str
            return jsonify({'ok': True, 'order': o})
    return jsonify({'error': 'Order not found'}), 404

@app.route('/api/orders/<int:shop_id>/<order_date>', methods=['DELETE'])
@require_role('admin')
def delete_order(shop_id, order_date):
    global orders
    orders = [o for o in orders if not (o['id']==shop_id and o['date']==order_date)]
    return jsonify({'ok': True})

@app.route('/api/products', methods=['GET'])
@require_role('admin','worker')
def get_products():
    return jsonify(product_list)

@app.route('/api/products', methods=['POST'])
@require_role('admin')
def add_product():
    name = request.get_json().get('name','').strip()
    if name and name not in product_list: product_list.append(name)
    return jsonify({'ok': True, 'products': product_list})

@app.route('/api/products/<int:idx>', methods=['DELETE'])
@require_role('admin')
def delete_product(idx):
    if 0 <= idx < len(product_list): product_list.pop(idx)
    return jsonify({'ok': True, 'products': product_list})

@app.route('/api/analytics/orders-by-shop', methods=['GET'])
@require_role('admin')
def analytics_by_shop():
    sid   = request.args.get('id', type=int)
    start = request.args.get('start','')
    end   = request.args.get('end','')
    return jsonify([o for o in orders if o['id']==sid and start<=o['date']<=end])

@app.route('/api/analytics/orders-by-area', methods=['GET'])
@require_role('admin')
def analytics_by_area():
    area  = request.args.get('area','')
    start = request.args.get('start','')
    end   = request.args.get('end','')
    return jsonify([o for o in orders if o['area']==area and start<=o['date']<=end])

@app.route('/api/analytics/demand', methods=['GET'])
@require_role('admin')
def analytics_demand():
    start = request.args.get('start','')
    end   = request.args.get('end','')
    demand = {}
    for o in orders:
        if start <= o['date'] <= end and o.get('item'):
            for part in o['item'].split(','):
                if not part.strip(): continue
                pcs = part.rsplit('-',1)
                if len(pcs)==2:
                    demand[pcs[0]] = demand.get(pcs[0],0) + int(pcs[1])
    return jsonify(demand)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
