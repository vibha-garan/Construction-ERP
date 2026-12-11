<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>RRR Construction ERP</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {
      --ink: #3a2f2a;
      --muted: #88786e;
      --line: #eaded5;
      --surface: #fffaf6;
      --canvas: #f4ede7;
      --nav: #342821;
      --orange: #9b5b40;
      --orange-dark: #7c4934;
      --green: #52765b;
      --red: #9c5348;
      --blue: #8b6a57;
      --yellow: #bd945f;
      --shadow: 0 8px 22px rgba(69, 46, 34, .08);
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Manrope", sans-serif;
      color: var(--ink);
      background: var(--canvas);
      font-size: 14px;
    }
    button, input, select, textarea { font: inherit; }
    button { cursor: pointer; }

    .app { min-height: 100vh; display: grid; grid-template-columns: 238px 1fr; }
    .sidebar {
      position: fixed;
      inset: 0 auto 0 0;
      width: 238px;
      background: var(--nav);
      color: #f7eee7;
      display: flex;
      flex-direction: column;
      z-index: 20;
    }
    .brand {
      height: 74px;
      display: flex;
      align-items: center;
      gap: 11px;
      padding: 0 22px;
      color: white;
      border-bottom: 1px solid rgba(255,255,255,.1);
    }
    .brand-mark {
      width: 35px; height: 35px;
      border: 2px solid var(--orange);
      border-radius: 9px;
      display: grid;
      place-items: center;
      color: var(--orange);
      font-weight: 800;
      transform: rotate(45deg);
    }
    .brand-mark span { transform: rotate(-45deg); font-size:9px; letter-spacing:-1px; }
    .brand strong { font-size: 14px; letter-spacing: -.3px; white-space:nowrap; }

    .nav { padding: 16px 12px; overflow-y: auto; }
    .nav-group-toggle {
      width:100%;
      min-height:43px;
      border:0;
      border-radius:8px;
      background:transparent;
      color:#f7eee7;
      display:flex;
      align-items:center;
      justify-content:space-between;
      gap:10px;
      padding:0 12px;
      margin:2px 0;
      text-align:left;
      font-size:12px;
      font-weight:700;
    }
    .nav-group-toggle:hover { background:rgba(255,255,255,.08); color:white; }
    .nav-chevron { color:#cbbcb1; transition:transform .18s ease; }
    .nav-group-toggle[aria-expanded="true"] .nav-chevron { transform:rotate(180deg); }
    .nav-group .nav-item { padding-left:20px; font-size:12px; }
    .nav-group[hidden] { display:none; }
    .nav-group-label { display:flex; align-items:center; gap:10px; }
    .nav-operation-icon {
      width:32px;
      height:32px;
      display:grid;
      place-items:center;
      flex:none;
      border-radius:9px;
      background:rgba(255,255,255,.08);
      color:#e4b996;
    }
    .nav-operation-icon svg { width:18px; height:18px; }
    .nav-item-operation-icon {
      width:28px;
      height:28px;
      display:grid;
      place-items:center;
      flex:none;
      border-radius:8px;
      background:rgba(255,255,255,.08);
      color:#e4b996;
    }
    .nav-item-operation-icon svg { width:16px; height:16px; }
    .nav-item {
      width: 100%;
      height: 43px;
      border: 0;
      border-radius: 8px;
      background: transparent;
      color: #f7eee7;
      display: flex;
      align-items: center;
      gap: 11px;
      padding: 0 12px;
      margin: 2px 0;
      text-align: left;
    }
    .nav-item:hover { background: rgba(255,255,255,.08); color: white; }
    .nav-item.active { background: var(--orange); color: #fff; box-shadow: 0 5px 14px rgba(17,11,8,.22); }
    .nav-icon { width: 18px; text-align: center; font-size: 15px; }
    .sidebar-footer {
      margin-top: auto;
      padding: 14px 18px;
      border-top: 1px solid rgba(255,255,255,.1);
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .avatar {
      width: 36px; height: 36px;
      border-radius: 50%;
      background: #f4ede7;
      color: var(--nav);
      display: grid;
      place-items: center;
      font-weight: 800;
    }
    .sidebar-footer small { display:block; color:#cbbcb1; margin-top:2px; }

    .main { grid-column: 2; min-width: 0; }
    .topbar {
      height: 74px;
      background: var(--surface);
      border-bottom: 1px solid var(--line);
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 28px;
      position: sticky;
      top: 0;
      z-index: 10;
    }
    .topbar h1 { font-size: 20px; margin: 0; letter-spacing: -.5px; }
    .page-title-wrap { display:flex; align-items:center; gap:9px; }
    .demo-badge { border-radius:99px; padding:4px 8px; background:#f0e2d7; color:#865a42; font-size:9px; font-weight:800; letter-spacing:.7px; }
    .top-actions { display:flex; align-items:center; gap:10px; }
    .search {
      width: 220px;
      height: 38px;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 0 12px 0 36px;
      background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' fill='none' stroke='%237d857f' stroke-width='2'%3E%3Ccircle cx='7' cy='7' r='5'/%3E%3Cpath d='m11 11 4 4'/%3E%3C/svg%3E") no-repeat 12px center;
      outline: none;
    }
    .icon-btn {
      width: 38px; height:38px;
      border:1px solid var(--line);
      border-radius:8px;
      background:var(--surface);
      color:var(--muted);
    }
    .btn {
      height: 40px;
      border: 0;
      border-radius: 8px;
      padding: 0 15px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      font-weight: 700;
    }
    .btn-primary { background: var(--orange); color:white; }
    .btn-primary:hover { background: var(--orange-dark); }
    .btn-outline { background:var(--surface); border:1px solid var(--line); color:var(--ink); }

    .content { padding: 24px 28px 40px; }
    .demo-notice {
      display:flex; align-items:center; justify-content:space-between; gap:12px;
      margin-bottom:18px; padding:11px 14px;
      border:1px solid #eadbd0; border-left:4px solid var(--orange);
      border-radius:8px; background:#fbf4ee; color:#74645a; font-size:12px;
    }
    .demo-notice strong { color:#48372f; }
    .page { display:none; }
    .page.active { display:block; animation: appear .18s ease; }
    @keyframes appear { from { opacity:0; transform:translateY(3px); } }
    .dashboard-welcome {
      position:relative;
      display:flex;
      align-items:center;
      justify-content:space-between;
      gap:20px;
      min-height:126px;
      margin-bottom:18px;
      padding:22px 24px;
      overflow:hidden;
      border:1px solid #eadbd0;
      border-radius:12px;
      background:linear-gradient(112deg,#f3e4d9 0%,#fbf5ef 62%,#f7ece3 100%);
    }
    .dashboard-welcome::after {
      content:"";
      position:absolute;
      width:230px;
      height:230px;
      right:100px;
      top:-132px;
      border-radius:50%;
      background:rgba(155,91,64,.08);
    }
    .welcome-eyebrow { color:#8a6049; font-size:10px; font-weight:800; letter-spacing:1.2px; }
    .dashboard-welcome h2 { margin:5px 0 4px; font-size:22px; letter-spacing:-.6px; }
    .dashboard-welcome p { margin:0; color:var(--muted); font-size:12px; }
    .welcome-aside {
      position:relative;
      z-index:1;
      padding:12px 16px;
      border-left:1px solid #dcc7b8;
      color:#765944;
      font-size:12px;
      font-weight:700;
    }

    .metrics {
      display:grid;
      grid-template-columns: repeat(4, minmax(0,1fr));
      gap:14px;
      margin-bottom:18px;
    }
    .lifecycle-metrics { grid-template-columns:repeat(5,minmax(0,1fr)); }
    .metric {
      background:var(--surface);
      border:1px solid var(--line);
      border-radius:10px;
      padding:17px;
      box-shadow:var(--shadow);
    }
    .metric-head { display:flex; justify-content:space-between; align-items:flex-start; }
    .metric-label { color:var(--muted); font-size:12px; font-weight:700; }
    .metric-value { margin-top:8px; font-size:24px; font-weight:800; letter-spacing:-1px; }
    .metric-change { margin-top:7px; color:var(--muted); font-size:11px; }
    .up { color:var(--green); font-weight:800; }
    .down { color:var(--red); font-weight:800; }
    .metric-icon {
      width:38px;height:38px;border-radius:9px;
      display:grid;place-items:center;
      background:#f3e7dd;color:var(--orange);
    }

    .grid-2 { display:grid; grid-template-columns: 1.55fr 1fr; gap:18px; }
    .card {
      background:var(--surface);
      border:1px solid var(--line);
      border-radius:10px;
      box-shadow:var(--shadow);
      margin-bottom:18px;
    }
    .card-head {
      min-height:58px;
      padding:14px 17px;
      display:flex;
      align-items:center;
      justify-content:space-between;
      border-bottom:1px solid var(--line);
    }
    .card-head h3 { margin:0; font-size:14px; }
    .card-body { padding:17px; }
    .tabs-mini { display:flex; gap:17px; }
    .tabs-mini button {
      border:0;      background:var(--surface);color:var(--muted);
      padding:4px 0;font-weight:700;font-size:12px;
      border-bottom:2px solid transparent;
    }
    .tabs-mini button.active { color:var(--orange); border-bottom-color:var(--orange); }
    .attendance-tabs { margin:0 0 14px; border-bottom:1px solid var(--line); }

    .project-row {
      display:grid;
      grid-template-columns: 2fr 1fr 1fr 80px;
      align-items:center;
      gap:10px;
      min-height:68px;
      border-bottom:1px solid #eee9df;
    }
    .project-row:last-child { border-bottom:0; }
    .project-name { display:flex; align-items:center; gap:11px; }
    .project-logo {
      width:38px;height:38px;border-radius:8px;
      display:grid;place-items:center;
      background:#f0e5dc;color:#865a42;font-weight:800;
    }
    .project-name strong { display:block; font-size:13px; }
    .project-name small { color:var(--muted); }
    .progress-wrap small { display:flex; justify-content:space-between; color:var(--muted); margin-bottom:6px; }
    .progress { height:6px; background:#e4e6df; border-radius:99px; overflow:hidden; }
    .progress span { display:block;height:100%;border-radius:99px;background:var(--green); }
    .status {
      display:inline-flex; align-items:center; gap:6px;
      border-radius:99px; padding:5px 9px;
      font-size:11px;font-weight:800;
    }
    .status::before { content:""; width:6px;height:6px;border-radius:50%; background:currentColor; }
    .status-progress { color:#52765b; background:#e8efe7; }
    .status-planning { color:#8c6740; background:#f3e9dc; }
    .status-delayed { color:#9c5348; background:#f5e7e2; }

    .chart { height:210px; display:flex; align-items:flex-end; gap:14px; padding:10px 4px 24px; border-bottom:1px solid var(--line); position:relative; }
    .chart::before {
      content:""; position:absolute; inset:10px 0 24px;
      background: repeating-linear-gradient(to bottom, #e8e4da 0, #e8e4da 1px, transparent 1px, transparent 52px);
    }
    .bar-group { flex:1; height:100%; display:flex; align-items:flex-end; justify-content:center; gap:4px; position:relative; z-index:1; }
    .bar { width:14px; border-radius:4px 4px 0 0; }
    .bar.actual { background:var(--orange); }
    .bar.budget { background:var(--yellow); }
    .bar-label { position:absolute; bottom:-21px; font-size:10px; color:var(--muted); }

    .activity-item { display:flex; gap:11px; padding:11px 0; border-bottom:1px solid #eee9df; }
    .activity-item:last-child { border:0; }
    .activity-dot { width:9px;height:9px;border-radius:50%;margin-top:5px;background:var(--orange); }
    .activity-item p { margin:0;font-size:12px;line-height:1.5; }
    .activity-item small { color:var(--muted); }

    .table { width:100%; border-collapse:collapse; }
    .table th { text-align:left; color:var(--muted); font-size:10px; letter-spacing:.5px; text-transform:uppercase; padding:10px 14px; background:#f8f1eb; }
    .table td { padding:12px 14px; border-top:1px solid var(--line); font-size:12px; }
    .table tr:hover td { background:#fcf5ef; }
    .table-wrap { overflow-x:auto; }
    .menu-btn { border:0; background:transparent; color:var(--muted); }
    .muted { color:var(--muted); }
    .badge { display:inline-flex; border-radius:99px; padding:5px 9px; font-size:10px; font-weight:800; }
    .badge-green { background:#e8efe7;color:#52765b; }
    .badge-yellow { background:#f3e9dc;color:#8c6740; }
    .badge-red { background:#f5e7e2;color:#9c5348; }
    .badge-blue { background:#f0e8e2;color:#765944; }

    .toolbar { display:flex; gap:10px; margin-bottom:14px; }
    .filter { height:40px;border:1px solid var(--line);border-radius:8px;background:white;padding:0 11px;color:var(--ink);outline:none; }

    .modal-backdrop {
      position:fixed; inset:0; background:rgba(49,56,50,.46);
      display:none; align-items:center; justify-content:center; z-index:100;
      padding:20px;
    }
    .modal-backdrop.open { display:flex; }
    .modal { width:min(560px, 100%); max-height:calc(100vh - 40px); overflow-y:auto; background:var(--surface); border-radius:12px; box-shadow:0 24px 60px rgba(40,45,40,.22); }
    .modal-head { height:60px; display:flex; align-items:center; justify-content:space-between; padding:0 20px; border-bottom:1px solid var(--line); }
    .modal-head h3 { margin:0; }
    .modal-body { padding:20px; }
    .modal-foot { display:flex; justify-content:flex-end; gap:8px; padding:14px 20px; border-top:1px solid var(--line); }
    .form-grid { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
    .form-group label { display:block; font-size:11px; font-weight:800; margin-bottom:7px; }
    .form-group input, .form-group select, .form-group textarea {
      width:100%; height:40px; border:1px solid var(--line); border-radius:8px; padding:0 10px; outline:none;
    }
    .form-group textarea { height:72px; resize:vertical; padding-top:9px; }
    .project-status-btn { height:30px; padding:0 9px; font-size:11px; }
    .type-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; }
    .type-card { background:var(--surface); border:1px solid var(--line); border-radius:10px; padding:17px; box-shadow:var(--shadow); }
    .type-card h3 { margin:0 0 7px; font-size:14px; }
    .type-card p { margin:0 0 11px; color:var(--muted); font-size:12px; line-height:1.55; }
    .type-card ul, .needs-list { margin:0; padding-left:18px; color:#65756b; font-size:11px; line-height:1.7; }
    .needs-note { margin:0 0 16px; padding:11px 14px; background:#f8eee5; border:1px solid #eadbd0; border-radius:8px; color:#755744; font-size:12px; }

    .toast {
      position:fixed; right:24px; bottom:24px;
      background:var(--nav); color:white; padding:12px 16px;
      border-radius:8px; box-shadow:var(--shadow);
      transform:translateY(80px); opacity:0; transition:.25s; z-index:200;
    }
    .toast.show { transform:translateY(0); opacity:1; }

    @media (max-width:1100px) {
      .metrics { grid-template-columns:repeat(2,1fr); }
      .lifecycle-metrics { grid-template-columns:repeat(3,minmax(0,1fr)); }
      .grid-2 { grid-template-columns:1fr; }
      .type-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
    }
    @media (max-width:760px) {
      .app { grid-template-columns:1fr; }
      .sidebar { transform:translateX(-100%); transition:.25s; }
      .sidebar.open { transform:translateX(0); }
      .main { grid-column:1; }
      .topbar { padding:0 16px; }
      .topbar h1 { font-size:16px; }
      .search { display:none; }
      .content { padding:16px; }
      .demo-notice { align-items:flex-start; flex-direction:column; }
      .dashboard-welcome { align-items:flex-start; flex-direction:column; gap:12px; }
      .welcome-aside { padding:8px 0 0; border-left:0; border-top:1px solid #dcc7b8; }
      .metrics { grid-template-columns:1fr 1fr; }
      .lifecycle-metrics { grid-template-columns:1fr 1fr; }
      .project-row { grid-template-columns:2fr 1fr 70px; }
      .project-row > :nth-child(3) { display:none; }
      .type-grid { grid-template-columns:1fr; }
    }
  </style>
</head>
<body>
  <div class="app">
    <aside class="sidebar" id="sidebar">
      <div class="brand">
        <div class="brand-mark" aria-hidden="true"><span>RRR</span></div>
        <strong>RRR Construction</strong>
      </div>
      <nav class="nav">
        <button class="nav-item active" data-page="dashboard"><span class="nav-icon">⌂</span> Dashboard</button>
        <button class="nav-group-toggle" type="button" aria-expanded="false" aria-controls="projectSiteNav">
          <span class="nav-group-label"><span class="nav-operation-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18M5 21V7l7-4 7 4v14M9 21v-7h6v7M9 9h.01M15 9h.01"/></svg></span>Project & Site</span><span class="nav-chevron">⌄</span>
        </button>
        <div class="nav-group" id="projectSiteNav" hidden>
          <button class="nav-item" data-page="projects"><span class="nav-icon">▦</span> Projects</button>
          <button class="nav-item" data-page="constructionTypes"><span class="nav-icon">▧</span> Construction Types & Needs</button>
          <button class="nav-item" data-page="tasks"><span class="nav-icon">✓</span> Tasks & Daily Logs</button>
        </div>
        <button class="nav-group-toggle" type="button" aria-expanded="false" aria-controls="materialsNav">
          <span class="nav-group-label"><span class="nav-operation-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 3 9 4.5v9L12 21l-9-4.5v-9L12 3Z"/><path d="m3.5 7.7 8.5 4.4 8.5-4.4M12 12v9"/></svg></span>Materials & Procurement</span><span class="nav-chevron">⌄</span>
        </button>
        <div class="nav-group" id="materialsNav" hidden>
          <button class="nav-item" data-page="materials"><span class="nav-icon">◆</span> Materials</button>
          <button class="nav-item" data-page="wastage"><span class="nav-icon">↘</span> Material Wastage</button>
          <button class="nav-item" data-page="stock"><span class="nav-icon">⇄</span> Stock In / Out</button>
          <button class="nav-item" data-page="bom"><span class="nav-icon">▤</span> Bill of Materials</button>
          <button class="nav-item" data-page="mrp"><span class="nav-icon">◫</span> Manufacturing MRP</button>
          <button class="nav-item" data-page="procurement"><span class="nav-icon">▱</span> Procurement</button>
          <button class="nav-item" data-page="vendors"><span class="nav-icon">♙</span> Vendors & Clients</button>
        </div>
        <button class="nav-group-toggle" type="button" aria-expanded="false" aria-controls="resourcesNav">
          <span class="nav-group-label"><span class="nav-operation-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 20h18M5 20v-3a7 7 0 0 1 14 0v3M12 10v7M5 14h14M8 10 7 7m9 3 1-3"/></svg></span>Equipment & Resources</span><span class="nav-chevron">⌄</span>
        </button>
        <div class="nav-group" id="resourcesNav" hidden>
          <button class="nav-item" data-page="equipment"><span class="nav-icon">⚙</span> Equipment</button>
          <button class="nav-item" data-page="assets"><span class="nav-icon">◇</span> Asset Management</button>
          <button class="nav-item" data-page="maintenance"><span class="nav-icon">⌑</span> Maintenance Report</button>
          <button class="nav-item" data-page="accounts"><span class="nav-icon">₹</span> Accounts</button>
          <button class="nav-item" data-page="reports"><span class="nav-icon">▥</span> Reports</button>
        </div>
        <button class="nav-item" data-page="labor"><span class="nav-item-operation-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 4h8l1 2h3v15H4V6h3l1-2Z"/><path d="m8 13 2 2 5-5M8 18h8"/></svg></span>Attendance</button>
      </nav>
      <div class="sidebar-footer">
        <div class="avatar">AK</div>
        <div><strong>Demo Administrator</strong><small>Sample workspace</small></div>
      </div>
    </aside>

    <main class="main">
      <header class="topbar">
        <div style="display:flex;align-items:center;gap:10px">
          <button class="icon-btn" id="menuBtn" style="display:none">☰</button>
          <div class="page-title-wrap"><h1 id="pageTitle">Dashboard</h1><span class="demo-badge">DEMO</span></div>
        </div>
        <div class="top-actions">
          <input class="search" id="globalSearch" placeholder="Search projects, materials..." aria-label="Search projects and materials">
          <button class="icon-btn" id="notificationsBtn" title="Notifications" aria-label="Notifications">♢</button>
          <button class="btn btn-primary" id="addBtn">＋ New Project</button>
        </div>
      </header>

      <div class="content">
        <div class="demo-notice">
          <span><strong>Customer demo workspace.</strong> Sample data only; records are saved in this browser and are not shared with other users.</span>
          <button class="btn btn-outline" style="height:32px" data-go="constructionTypes">Explore construction workflows</button>
        </div>
        <section class="page active" id="dashboard">
          <div class="dashboard-welcome">
            <div>
              <div class="welcome-eyebrow">RRR CONSTRUCTION ERP</div>
              <h2>Welcome back, Demo Administrator</h2>
              <p>Here’s a look at your construction portfolio and project activity.</p>
            </div>
            <div class="welcome-aside">Project portfolio overview</div>
          </div>
          <div class="metrics lifecycle-metrics">
            <div class="metric"><div class="metric-head"><div><div class="metric-label">Active Projects</div><div class="metric-value" id="projectInProgressCount">0</div></div><div class="metric-icon">▦</div></div><div class="metric-change">Currently in progress</div></div>
            <div class="metric"><div class="metric-head"><div><div class="metric-label">Starting Soon</div><div class="metric-value" id="projectStartingSoonCount">0</div></div><div class="metric-icon">◷</div></div><div class="metric-change">Planned within 30 days</div></div>
            <div class="metric"><div class="metric-head"><div><div class="metric-label">Not Started</div><div class="metric-value" id="projectNotStartedCount">0</div></div><div class="metric-icon">○</div></div><div class="metric-change">No near-term start recorded</div></div>
            <div class="metric"><div class="metric-head"><div><div class="metric-label">On Hold</div><div class="metric-value" id="projectOnHoldCount">0</div></div><div class="metric-icon">Ⅱ</div></div><div class="metric-change">Paused projects</div></div>
            <div class="metric"><div class="metric-head"><div><div class="metric-label">Completed</div><div class="metric-value" id="projectCompletedCount">0</div></div><div class="metric-icon">✓</div></div><div class="metric-change">Finished projects</div></div>
          </div>

          <div class="grid-2">
            <div>
              <div class="card">
                <div class="card-head"><h3>Project Portfolio</h3><button class="btn btn-outline" style="height:32px" data-go="projects">View all</button></div>
                <div class="card-body" style="padding:0 17px">
                  <div class="project-row"><div class="project-name"><div class="project-logo">RB</div><div><strong>Riverbend Business Park</strong><small>Ahmedabad • 2026</small></div></div><div class="progress-wrap"><small><span>Progress</span><b>72%</b></small><div class="progress"><span style="width:72%"></span></div></div><div><span class="status status-progress">On Track</span></div><button class="menu-btn">•••</button></div>
                  <div class="project-row"><div class="project-name"><div class="project-logo">SH</div><div><strong>Shivam Heights</strong><small>Surat • Starts 20 Dec</small></div></div><div class="progress-wrap"><small><span>Progress</span><b>0%</b></small><div class="progress"><span style="width:0%;background:var(--yellow)"></span></div></div><div><span class="status status-planning">Not Started</span></div><button class="menu-btn">•••</button></div>
                  <div class="project-row"><div class="project-name"><div class="project-logo">MV</div><div><strong>Meera Valley Villas</strong><small>Vadodara • Villas</small></div></div><div class="progress-wrap"><small><span>Progress</span><b>31%</b></small><div class="progress"><span style="width:31%;background:var(--red)"></span></div></div><div><span class="status status-delayed">Delayed</span></div><button class="menu-btn">•••</button></div>
                </div>
              </div>

              <div class="card">
                <div class="card-head"><h3>Cost Overview</h3><div class="tabs-mini"><button class="active">6 Months</button><button>12 Months</button></div></div>
                <div class="card-body">
                  <div class="chart" id="costChart">
                    <div class="bar-group"><div class="bar actual" style="height:58%"></div><div class="bar budget" style="height:68%"></div><span class="bar-label">Jul</span></div>
                    <div class="bar-group"><div class="bar actual" style="height:72%"></div><div class="bar budget" style="height:76%"></div><span class="bar-label">Aug</span></div>
                    <div class="bar-group"><div class="bar actual" style="height:65%"></div><div class="bar budget" style="height:70%"></div><span class="bar-label">Sep</span></div>
                    <div class="bar-group"><div class="bar actual" style="height:82%"></div><div class="bar budget" style="height:79%"></div><span class="bar-label">Oct</span></div>
                    <div class="bar-group"><div class="bar actual" style="height:76%"></div><div class="bar budget" style="height:85%"></div><span class="bar-label">Nov</span></div>
                    <div class="bar-group"><div class="bar actual" style="height:88%"></div><div class="bar budget" style="height:91%"></div><span class="bar-label">Dec</span></div>
                  </div>
                </div>
              </div>
            </div>

            <div>
              <div class="card">
                <div class="card-head"><h3>Recent Activity</h3><button class="menu-btn">View all</button></div>
                <div class="card-body">
                  <div class="activity-item"><div class="activity-dot"></div><div><p><strong>Rajesh Patel</strong> submitted a material request</p><small>20 minutes ago • Riverbend</small></div></div>
                  <div class="activity-item"><div class="activity-dot" style="background:var(--green)"></div><div><p><strong>PO #BC-1842</strong> was approved</p><small>1 hour ago • ₹12.4 Lakh</small></div></div>
                  <div class="activity-item"><div class="activity-dot" style="background:var(--blue)"></div><div><p><strong>Daily log</strong> completed at Shivam Heights</p><small>3 hours ago • 42 workers</small></div></div>
                  <div class="activity-item"><div class="activity-dot" style="background:var(--red)"></div><div><p><strong>Invoice #INV-927</strong> is overdue</p><small>Yesterday • ₹3.8 Lakh</small></div></div>
                </div>
              </div>
              <div class="card">
                <div class="card-head"><h3>Project Health</h3></div>
                <div class="card-body">
                  <div style="display:flex;justify-content:space-around;text-align:center">
                    <div><div style="width:74px;height:74px;border:8px solid #e8efe7;border-top-color:var(--green);border-radius:50%;display:grid;place-items:center;font-weight:800">8</div><small class="muted">On track</small></div>
                    <div><div style="width:74px;height:74px;border:8px solid #f3e9dc;border-top-color:var(--yellow);border-radius:50%;display:grid;place-items:center;font-weight:800">3</div><small class="muted">At risk</small></div>
                    <div><div style="width:74px;height:74px;border:8px solid #f5e7e2;border-top-color:var(--red);border-radius:50%;display:grid;place-items:center;font-weight:800">1</div><small class="muted">Delayed</small></div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section class="page" id="projects">
          <div class="toolbar"><input class="search" placeholder="Search projects"><select class="filter" id="projectStatusFilter"><option>All statuses</option><option>In Progress</option><option>Not Started</option><option>On Hold</option><option>Completed</option></select><select class="filter"><option>All locations</option></select></div>
          <div class="card"><div class="card-head"><h3>All Projects</h3><span class="muted" id="projectCount">4 projects</span></div><div class="table-wrap"><table class="table"><thead><tr><th>Project</th><th>Client</th><th>Location</th><th>Type</th><th>Budget</th><th>Progress</th><th>Status</th><th>Actions</th></tr></thead><tbody id="projectTable">
            <tr data-project-id="seed-riverbend" data-project-status="In Progress" data-start-date="2026-07-01"><td><strong>Riverbend Business Park</strong></td><td>Riverbend Ltd.</td><td>Ahmedabad</td><td>Commercial & Retail</td><td>₹14.8 Cr</td><td>72%</td><td><span class="badge badge-green">In Progress</span></td><td><button class="btn btn-outline project-status-btn" type="button" aria-label="Update Riverbend Business Park">Update</button></td></tr>
            <tr data-project-id="seed-shivam" data-project-status="Not Started" data-start-date="2026-12-20"><td><strong>Shivam Heights</strong></td><td>Shivam Developers</td><td>Surat</td><td>Residential</td><td>₹8.4 Cr</td><td>0%</td><td><span class="badge badge-blue">Not Started</span></td><td><button class="btn btn-outline project-status-btn" type="button" aria-label="Update Shivam Heights">Update</button></td></tr>
            <tr data-project-id="seed-meera" data-project-status="In Progress" data-start-date="2026-05-01"><td><strong>Meera Valley Villas</strong></td><td>Meera Group</td><td>Vadodara</td><td>Residential</td><td>₹6.2 Cr</td><td>31%</td><td><span class="badge badge-green">In Progress</span></td><td><button class="btn btn-outline project-status-btn" type="button" aria-label="Update Meera Valley Villas">Update</button></td></tr>
            <tr data-project-id="seed-orchid" data-project-status="Not Started" data-start-date="2027-03-10"><td><strong>Orchid Corporate Center</strong></td><td>Orchid Realty</td><td>Gandhinagar</td><td>Commercial & Retail</td><td>₹11.6 Cr</td><td>0%</td><td><span class="badge badge-blue">Not Started</span></td><td><button class="btn btn-outline project-status-btn" type="button" aria-label="Update Orchid Corporate Center">Update</button></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="constructionTypes">
          <p class="needs-note">Choose a project type when creating a project to see its recommended ERP workflows. These are starting templates; confirm permits, codes, safety rules, and contract requirements with qualified local professionals.</p>
          <div class="type-grid" id="constructionTypeGrid"></div>
        </section>

        <section class="page" id="tasks">
          <div class="toolbar"><button class="btn btn-primary" id="addTaskBtn">＋ Add Task</button><select class="filter"><option>All projects</option></select><select class="filter"><option>This week</option></select></div>
          <div class="card"><div class="card-head"><h3>Tasks & Daily Logs</h3></div><div class="table-wrap"><table class="table"><thead><tr><th>Task</th><th>Project</th><th>Assigned To</th><th>Due Date</th><th>Priority</th><th>Status</th></tr></thead><tbody>
            <tr><td><strong>Structural inspection – Block C</strong></td><td>Riverbend</td><td>N. Sharma</td><td>10 Dec 2026</td><td><span class="badge badge-red">High</span></td><td><span class="badge badge-yellow">In Progress</span></td></tr>
            <tr><td>Concrete pour – Slab Level 4</td><td>Shivam Heights</td><td>V. Desai</td><td>11 Dec 2026</td><td><span class="badge badge-yellow">Medium</span></td><td><span class="badge badge-blue">Scheduled</span></td></tr>
            <tr><td>Update weekly safety report</td><td>All Projects</td><td>Safety Team</td><td>12 Dec 2026</td><td><span class="badge badge-blue">Normal</span></td><td><span class="badge badge-green">Completed</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="materials">
          <div class="toolbar"><button class="btn btn-primary" id="addMaterialBtn">＋ Add Material</button><input class="search" placeholder="Search inventory"><select class="filter"><option>All categories</option><option>Cement</option><option>Steel</option></select></div>
          <div class="metrics" style="grid-template-columns:repeat(3,1fr)">
            <div class="metric"><div class="metric-label">Inventory Value</div><div class="metric-value">₹1.86 Cr</div><div class="metric-change">Across 5 stores</div></div>
            <div class="metric"><div class="metric-label">Low Stock Items</div><div class="metric-value" id="lowStockCount">0</div><div class="metric-change">Based on current inventory</div></div>
            <div class="metric"><div class="metric-label">Inventory Items</div><div class="metric-value" id="inventoryItemCount">0</div><div class="metric-change">Tracked materials</div></div>
          </div>
          <div class="card"><div class="card-head"><h3>Inventory</h3></div><div class="table-wrap"><table class="table"><thead><tr><th>Material</th><th>Category</th><th>Quantity</th><th>Unit</th><th>Available</th><th>Status</th></tr></thead><tbody id="materialInventory">
            <tr><td><strong>OPC Cement – 43 Grade</strong></td><td>Cement</td><td>4,800</td><td>Bags</td><td>1,240</td><td><span class="badge badge-green">Available</span></td></tr>
            <tr><td><strong>TMT Steel Bar – 12 mm</strong></td><td>Steel</td><td>82</td><td>Tonnes</td><td>18</td><td><span class="badge badge-yellow">Low Stock</span></td></tr>
            <tr><td><strong>River Sand</strong></td><td>Aggregate</td><td>1,200</td><td>Cubic m</td><td>86</td><td><span class="badge badge-red">Critical</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="wastage">
          <div class="toolbar"><button class="btn btn-primary add-entry" data-title="Record Material Wastage">＋ Record Wastage</button><select class="filter"><option>All projects</option><option>Riverbend</option><option>Shivam Heights</option></select><select class="filter"><option>This month</option><option>Last month</option></select></div>
          <div class="metrics" style="grid-template-columns:repeat(3,1fr)">
            <div class="metric"><div class="metric-label">Recorded Wastage Cost</div><div class="metric-value" id="wastageCostTotal">₹0</div><div class="metric-change">Sum of listed records</div></div>
            <div class="metric"><div class="metric-label">Wastage Records</div><div class="metric-value" id="wastageRecordCount">0</div><div class="metric-change">Recorded incidents</div></div>
            <div class="metric"><div class="metric-label">Needs Review</div><div class="metric-value" id="wastageReviewCount">0</div><div class="metric-change">Not yet approved</div></div>
          </div>
          <div class="card"><div class="card-head"><h3>Wastage Records</h3></div><div class="table-wrap"><table class="table"><thead><tr><th>Record</th><th>Material</th><th>Project</th><th>Quantity</th><th>Cost</th><th>Reason</th><th>Status</th></tr></thead><tbody id="wastageRecords">
            <tr><td><strong>MW-1042</strong></td><td>TMT Steel Bar</td><td>Riverbend</td><td>420 kg</td><td>₹38,200</td><td>Cutting loss</td><td><span class="badge badge-yellow">Reviewed</span></td></tr>
            <tr><td><strong>MW-1041</strong></td><td>OPC Cement</td><td>Shivam Heights</td><td>75 bags</td><td>₹28,500</td><td>Handling damage</td><td><span class="badge badge-green">Approved</span></td></tr>
            <tr><td><strong>MW-1038</strong></td><td>River Sand</td><td>Meera Valley</td><td>8.2 tonnes</td><td>₹41,000</td><td>Moisture loss</td><td><span class="badge badge-red">Investigating</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="stock">
          <div class="toolbar"><button class="btn btn-primary add-entry" data-title="Stock Entry">＋ Stock Entry</button><button class="btn btn-outline add-entry" data-title="Stock Issue">⇄ Stock Issue</button><select class="filter"><option>All movements</option><option>Stock In</option><option>Stock Out</option></select></div>
          <div class="metrics" style="grid-template-columns:repeat(3,1fr)">
            <div class="metric"><div class="metric-label">Stock In Transactions</div><div class="metric-value" id="stockInCount">0</div><div class="metric-change">Receipts logged</div></div>
            <div class="metric"><div class="metric-label">Stock Out Transactions</div><div class="metric-value" id="stockOutCount">0</div><div class="metric-change">Issues logged</div></div>
            <div class="metric"><div class="metric-label">Transfers</div><div class="metric-value" id="stockTransferCount">0</div><div class="metric-change">Transfer records</div></div>
          </div>
          <div class="card"><div class="card-head"><h3>Stock Transactions</h3></div><div class="table-wrap"><table class="table"><thead><tr><th>Transaction</th><th>Type</th><th>Material</th><th>Quantity</th><th>Store / Site</th><th>Date</th><th>Status</th></tr></thead><tbody id="stockRecords">
            <tr><td><strong>SI-2841</strong></td><td>Stock In</td><td>OPC Cement</td><td>600 bags</td><td>Central Store</td><td>10 Dec 2026</td><td><span class="badge badge-green">Received</span></td></tr>
            <tr><td><strong>SO-1948</strong></td><td>Stock Out</td><td>TMT Steel Bar</td><td>2.8 tonnes</td><td>Riverbend Site</td><td>10 Dec 2026</td><td><span class="badge badge-blue">Issued</span></td></tr>
            <tr><td><strong>ST-312</strong></td><td>Transfer</td><td>River Sand</td><td>40 tonnes</td><td>Depot → Shivam</td><td>09 Dec 2026</td><td><span class="badge badge-yellow">In Transit</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="bom">
          <div class="toolbar"><button class="btn btn-primary add-entry" data-title="Create BOM">＋ Create BOM</button><input class="search" placeholder="Search BOM"><select class="filter"><option>All project types</option><option>Residential</option><option>Commercial</option></select></div>
          <div class="card"><div class="card-head"><h3>Bill of Materials</h3><span class="muted" id="bomCount">0 BOMs</span></div><div class="table-wrap"><table class="table"><thead><tr><th>BOM Number</th><th>Product / Work Item</th><th>Project</th><th>Components</th><th>Estimated Cost</th><th>Revision</th><th>Status</th></tr></thead><tbody id="bomRecords">
            <tr><td><strong>BOM-RB-014</strong></td><td>RCC Slab – Level 4</td><td>Riverbend</td><td>9 items</td><td>₹18.6 Lakh</td><td>Rev 3</td><td><span class="badge badge-green">Approved</span></td></tr>
            <tr><td><strong>BOM-SH-008</strong></td><td>Residential Tower A</td><td>Shivam Heights</td><td>24 items</td><td>₹64.2 Lakh</td><td>Rev 1</td><td><span class="badge badge-yellow">In Review</span></td></tr>
            <tr><td><strong>BOM-MV-005</strong></td><td>Villa Structural Frame</td><td>Meera Valley</td><td>16 items</td><td>₹32.8 Lakh</td><td>Rev 2</td><td><span class="badge badge-green">Approved</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="mrp">
          <div class="toolbar"><button class="btn btn-primary add-entry" data-title="Run MRP Plan">＋ Run MRP</button><button class="btn btn-outline" id="createRequisitionBtn">Generate Purchase Requisition</button><select class="filter"><option>Current production plan</option></select></div>
          <div class="metrics" style="grid-template-columns:repeat(4,1fr)">
            <div class="metric"><div class="metric-label">Requirements</div><div class="metric-value" id="mrpRequirementCount">0</div></div>
            <div class="metric"><div class="metric-label">Material Shortages</div><div class="metric-value" id="mrpShortageCount">0</div></div>
            <div class="metric"><div class="metric-label">Action Required</div><div class="metric-value" id="mrpActionCount">0</div></div>
            <div class="metric"><div class="metric-label">Materials Available</div><div class="metric-value" id="mrpAvailableCount">0</div></div>
          </div>
          <div class="card"><div class="card-head"><h3>MRP Requirements</h3></div><div class="table-wrap"><table class="table"><thead><tr><th>Material</th><th>Required Date</th><th>Required Qty</th><th>Available Qty</th><th>Shortage</th><th>Recommended Action</th><th>Status</th></tr></thead><tbody id="mrpRecords">
            <tr><td><strong>TMT Steel Bar – 12 mm</strong></td><td>12 Dec 2026</td><td>5.2 tonnes</td><td>1.8 tonnes</td><td>3.4 tonnes</td><td>Purchase Order</td><td><span class="badge badge-red">Critical</span></td></tr>
            <tr><td><strong>OPC Cement – 43 Grade</strong></td><td>13 Dec 2026</td><td>1,200 bags</td><td>1,240 bags</td><td>—</td><td>Reserve stock</td><td><span class="badge badge-green">Available</span></td></tr>
            <tr><td><strong>River Sand</strong></td><td>14 Dec 2026</td><td>180 tonnes</td><td>86 tonnes</td><td>94 tonnes</td><td>Purchase Requisition</td><td><span class="badge badge-yellow">Action Needed</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="procurement">
          <div class="toolbar"><button class="btn btn-primary" id="addPOBtn">＋ Create Purchase Order</button><select class="filter"><option>All purchase orders</option></select></div>
          <div class="card"><div class="card-head"><h3>Purchase Orders</h3></div><div class="table-wrap"><table class="table"><thead><tr><th>PO Number</th><th>Vendor</th><th>Project</th><th>Amount</th><th>Order Date</th><th>Status</th></tr></thead><tbody>
            <tr><td><strong>PO-1842</strong></td><td>Metro Cement Co.</td><td>Riverbend</td><td>₹12.4 Lakh</td><td>08 Dec 2026</td><td><span class="badge badge-green">Approved</span></td></tr>
            <tr><td><strong>PO-1841</strong></td><td>Arvind Steel Works</td><td>Shivam Heights</td><td>₹28.7 Lakh</td><td>07 Dec 2026</td><td><span class="badge badge-yellow">Pending</span></td></tr>
            <tr><td><strong>PO-1838</strong></td><td>Shree Earth Movers</td><td>Meera Valley</td><td>₹6.1 Lakh</td><td>04 Dec 2026</td><td><span class="badge badge-blue">Received</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="equipment">
          <div class="toolbar"><button class="btn btn-primary">＋ Register Equipment</button><input class="search" placeholder="Search equipment"></div>
          <div class="metrics" style="grid-template-columns:repeat(3,1fr)">
            <div class="metric"><div class="metric-label">Total Equipment</div><div class="metric-value">46</div></div>
            <div class="metric"><div class="metric-label">In Use</div><div class="metric-value">31</div><div class="metric-change"><span class="up">67% utilization</span></div></div>
            <div class="metric"><div class="metric-label">Maintenance Due</div><div class="metric-value">5</div><div class="metric-change"><span class="down">2 overdue</span></div></div>
          </div>
          <div class="card"><div class="card-head"><h3>Equipment Fleet</h3></div><div class="table-wrap"><table class="table"><thead><tr><th>Equipment</th><th>ID</th><th>Site</th><th>Operator</th><th>Condition</th><th>Status</th></tr></thead><tbody>
            <tr><td><strong>Excavator JCB 215</strong></td><td>EQ-014</td><td>Meera Valley</td><td>M. Rathod</td><td>Good</td><td><span class="badge badge-green">In Use</span></td></tr>
            <tr><td><strong>Tower Crane TC-602</strong></td><td>EQ-008</td><td>Riverbend</td><td>S. Mehta</td><td>Excellent</td><td><span class="badge badge-green">In Use</span></td></tr>
            <tr><td><strong>Concrete Mixer CM-20</strong></td><td>EQ-021</td><td>Depot</td><td>—</td><td>Fair</td><td><span class="badge badge-yellow">Maintenance</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="assets">
          <div class="toolbar"><button class="btn btn-primary add-entry" data-title="Register Asset">＋ Register Asset</button><input class="search" placeholder="Search assets"><select class="filter"><option>All categories</option><option>Plant & Machinery</option><option>Vehicles</option><option>IT Equipment</option></select></div>
          <div class="metrics" style="grid-template-columns:repeat(4,1fr)">
            <div class="metric"><div class="metric-label">Registered Assets</div><div class="metric-value" id="assetCount">0</div></div>
            <div class="metric"><div class="metric-label">Registered Value</div><div class="metric-value" id="assetValue">₹0</div></div>
            <div class="metric"><div class="metric-label">Operational</div><div class="metric-value" id="operationalAssetCount">0</div></div>
            <div class="metric"><div class="metric-label">Under Maintenance</div><div class="metric-value" id="maintenanceAssetCount">0</div></div>
          </div>
          <div class="card"><div class="card-head"><h3>Asset Register</h3></div><div class="table-wrap"><table class="table"><thead><tr><th>Asset</th><th>Asset ID</th><th>Category</th><th>Location</th><th>Purchase Value</th><th>Condition</th><th>Status</th></tr></thead><tbody id="assetRecords">
            <tr><td><strong>Hydraulic Excavator JCB</strong></td><td>AST-0142</td><td>Plant & Machinery</td><td>Meera Valley</td><td>₹42.8 Lakh</td><td>Good</td><td><span class="badge badge-green">Operational</span></td></tr>
            <tr><td><strong>Pickup Truck – MH 12</strong></td><td>AST-0088</td><td>Vehicles</td><td>Central Depot</td><td>₹11.6 Lakh</td><td>Fair</td><td><span class="badge badge-yellow">Maintenance</span></td></tr>
            <tr><td><strong>Site Office Generator</strong></td><td>AST-0215</td><td>Plant & Machinery</td><td>Riverbend</td><td>₹8.2 Lakh</td><td>Excellent</td><td><span class="badge badge-green">Operational</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="maintenance">
          <div class="toolbar"><button class="btn btn-primary add-entry" data-title="Create Maintenance Report">＋ Create Report</button><select class="filter"><option>All maintenance types</option><option>Preventive</option><option>Breakdown</option><option>Inspection</option></select><button class="btn btn-outline" id="exportMaintenanceBtn">Export Report</button></div>
          <div class="metrics" style="grid-template-columns:repeat(4,1fr)">
            <div class="metric"><div class="metric-label">Open Requests</div><div class="metric-value" id="maintenanceOpenCount">0</div></div>
            <div class="metric"><div class="metric-label">Completed</div><div class="metric-value" id="maintenanceCompletedCount">0</div></div>
            <div class="metric"><div class="metric-label">Overdue</div><div class="metric-value" id="maintenanceOverdueCount">0</div></div>
            <div class="metric"><div class="metric-label">Reports Logged</div><div class="metric-value" id="maintenanceReportCount">0</div></div>
          </div>
          <div class="card"><div class="card-head"><h3>Maintenance Reports</h3></div><div class="table-wrap"><table class="table"><thead><tr><th>Report</th><th>Asset / Equipment</th><th>Type</th><th>Reported By</th><th>Scheduled Date</th><th>Cost</th><th>Status</th></tr></thead><tbody id="maintenanceRecords">
            <tr><td><strong>MR-2408</strong></td><td>Concrete Mixer CM-20</td><td>Breakdown</td><td>V. Desai</td><td>10 Dec 2026</td><td>₹18,400</td><td><span class="badge badge-yellow">In Progress</span></td></tr>
            <tr><td><strong>MR-2407</strong></td><td>Tower Crane TC-602</td><td>Inspection</td><td>S. Mehta</td><td>09 Dec 2026</td><td>₹6,200</td><td><span class="badge badge-green">Completed</span></td></tr>
            <tr><td><strong>MR-2402</strong></td><td>Pickup Truck – MH 12</td><td>Preventive</td><td>Fleet Team</td><td>07 Dec 2026</td><td>₹24,800</td><td><span class="badge badge-red">Overdue</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="labor">
          <div class="toolbar"><button class="btn btn-primary add-entry" data-title="Record Attendance">＋ Record Attendance</button><input class="search" placeholder="Search attendance records"></div>
          <div class="tabs-mini attendance-tabs" id="attendanceTabs" role="tablist" aria-label="Attendance operations">
            <button type="button" class="active" data-attendance-view="all" role="tab" aria-selected="true">Daily Attendance</button>
            <button type="button" data-attendance-view="Leave" role="tab" aria-selected="false">Leave Management</button>
            <button type="button" data-attendance-view="Overtime" role="tab" aria-selected="false">Overtime Tracking</button>
          </div>
          <div class="metrics" style="grid-template-columns:repeat(4,1fr)">
            <div class="metric"><div class="metric-label">Attendance Entries</div><div class="metric-value" id="attendanceRecordCount">0</div></div>
            <div class="metric"><div class="metric-label">Present</div><div class="metric-value" id="attendancePresentCount">0</div></div>
            <div class="metric"><div class="metric-label">Absent / Leave</div><div class="metric-value" id="attendanceAbsentCount">0</div></div>
            <div class="metric"><div class="metric-label">Hours Logged</div><div class="metric-value" id="attendanceHoursTotal">0.0</div></div>
          </div>
          <div class="card"><div class="card-head"><h3>Attendance Register</h3><span class="muted">Workers, staff, and contractors</span></div><div class="table-wrap"><table class="table"><thead><tr><th>Name</th><th>Type</th><th>Trade / Role</th><th>Project</th><th>Date</th><th>Shift</th><th>Check-in</th><th>Check-out</th><th>Hours</th><th>Leave reason</th><th>Status</th></tr></thead><tbody id="attendanceRecords">
            <tr><td><strong>Mahesh Rathod</strong></td><td>Worker</td><td>Operator</td><td>Meera Valley</td><td>10 Dec 2026</td><td>Day</td><td>08:02</td><td>18:10</td><td>10.1</td><td>—</td><td><span class="badge badge-green">Present</span></td></tr>
            <tr><td><strong>Rakesh Solanki</strong></td><td>Worker</td><td>Mason</td><td>Riverbend</td><td>10 Dec 2026</td><td>Day</td><td>07:55</td><td>17:40</td><td>9.7</td><td>—</td><td><span class="badge badge-green">Present</span></td></tr>
            <tr><td><strong>Imran Sheikh</strong></td><td>Worker</td><td>Welder</td><td>Shivam Heights</td><td>10 Dec 2026</td><td>Day</td><td>—</td><td>—</td><td>0.0</td><td>—</td><td><span class="badge badge-red">Absent</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="accounts">
          <div class="metrics">
            <div class="metric"><div class="metric-label">Total Receivable</div><div class="metric-value">₹9.42 Cr</div><div class="metric-change">38 invoices</div></div>
            <div class="metric"><div class="metric-label">Total Payable</div><div class="metric-value">₹3.18 Cr</div><div class="metric-change">21 bills</div></div>
            <div class="metric"><div class="metric-label">Cash Balance</div><div class="metric-value">₹1.74 Cr</div><div class="metric-change"><span class="up">+12%</span> this month</div></div>
            <div class="metric"><div class="metric-label">Overdue</div><div class="metric-value">₹42.6 Lakh</div><div class="metric-change"><span class="down">9 invoices</span></div></div>
          </div>
          <div class="card"><div class="card-head"><h3>Recent Transactions</h3><button class="btn btn-primary" style="height:34px">＋ New Entry</button></div><div class="table-wrap"><table class="table"><thead><tr><th>Reference</th><th>Party</th><th>Type</th><th>Date</th><th>Amount</th><th>Status</th></tr></thead><tbody>
            <tr><td>INV-927</td><td>Riverbend Ltd.</td><td>Invoice</td><td>05 Dec 2026</td><td>₹38.0 Lakh</td><td><span class="badge badge-red">Overdue</span></td></tr>
            <tr><td>BILL-442</td><td>Metro Cement Co.</td><td>Bill</td><td>08 Dec 2026</td><td>₹12.4 Lakh</td><td><span class="badge badge-yellow">Pending</span></td></tr>
            <tr><td>REC-210</td><td>Meera Group</td><td>Receipt</td><td>09 Dec 2026</td><td>₹64.2 Lakh</td><td><span class="badge badge-green">Cleared</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="vendors">
          <div class="toolbar"><button class="btn btn-primary">＋ Add Party</button><input class="search" placeholder="Search parties"></div>
          <div class="card"><div class="card-head"><h3>Vendors & Clients</h3></div><div class="table-wrap"><table class="table"><thead><tr><th>Party Name</th><th>Type</th><th>Contact</th><th>Phone</th><th>Outstanding</th><th>Status</th></tr></thead><tbody>
            <tr><td><strong>Riverbend Ltd.</strong></td><td>Client</td><td>Amit Shah</td><td>+91 98765 24010</td><td>₹38.0 Lakh</td><td><span class="badge badge-green">Active</span></td></tr>
            <tr><td><strong>Metro Cement Co.</strong></td><td>Vendor</td><td>Kunal Jain</td><td>+91 98240 81622</td><td>₹12.4 Lakh</td><td><span class="badge badge-green">Active</span></td></tr>
            <tr><td><strong>Arvind Steel Works</strong></td><td>Vendor</td><td>Priya Arvind</td><td>+91 97270 11820</td><td>₹28.7 Lakh</td><td><span class="badge badge-yellow">Review</span></td></tr>
          </tbody></table></div></div>
        </section>

        <section class="page" id="reports">
          <div class="toolbar"><select class="filter"><option>December 2026</option><option>November 2026</option></select><button class="btn btn-outline">Export Report</button></div>
          <div class="metrics" style="grid-template-columns:repeat(3,1fr)">
            <div class="metric"><div class="metric-label">Estimated Revenue</div><div class="metric-value">₹48.6 Cr</div></div>
            <div class="metric"><div class="metric-label">Cost to Date</div><div class="metric-value">₹31.2 Cr</div></div>
            <div class="metric"><div class="metric-label">Gross Margin</div><div class="metric-value">35.8%</div></div>
          </div>
          <div class="card"><div class="card-head"><h3>Project Financial Summary</h3></div><div class="table-wrap"><table class="table"><thead><tr><th>Project</th><th>Contract Value</th><th>Cost Incurred</th><th>Forecast</th><th>Margin</th></tr></thead><tbody>
            <tr><td>Riverbend Business Park</td><td>₹14.8 Cr</td><td>₹8.9 Cr</td><td>₹13.1 Cr</td><td><span class="badge badge-green">11.5%</span></td></tr>
            <tr><td>Shivam Heights</td><td>₹8.4 Cr</td><td>₹4.1 Cr</td><td>₹7.8 Cr</td><td><span class="badge badge-green">7.1%</span></td></tr>
            <tr><td>Meera Valley Villas</td><td>₹6.2 Cr</td><td>₹2.6 Cr</td><td>₹6.8 Cr</td><td><span class="badge badge-red">-9.7%</span></td></tr>
          </tbody></table></div></div>
        </section>
      </div>
    </main>
  </div>

  <div class="modal-backdrop" id="modal">
    <div class="modal">
      <div class="modal-head"><h3 id="modalTitle">Create New Entry</h3><button class="menu-btn" id="closeModal">✕</button></div>
      <form id="entryForm">
        <div class="modal-body"><div class="form-grid" id="entryFields"></div></div>
        <div class="modal-foot"><button class="btn btn-outline" id="cancelModal" type="button">Cancel</button><button class="btn btn-primary" id="saveModal" type="submit">Save Entry</button></div>
      </form>
    </div>
  </div>
  <div class="toast" id="toast">Entry saved successfully</div>

  <script>
    const titles = {
      dashboard:"Dashboard", projects:"Projects", tasks:"Tasks & Daily Logs",
      constructionTypes:"Construction Types & Needs",
      materials:"Materials & Inventory", wastage:"Material Wastage",
      stock:"Stock In / Out", bom:"Bill of Materials",
      mrp:"Manufacturing Resource Planning", procurement:"Procurement",
      equipment:"Equipment", assets:"Asset Management",
      maintenance:"Maintenance Report", labor:"Attendance",
      accounts:"Accounts", vendors:"Vendors & Clients", reports:"Reports"
    };

    const addLabels = {
      dashboard:"＋ New Project", projects:"＋ New Project",
      constructionTypes:"＋ New Project", tasks:"＋ Add Task",
      materials:"＋ Add Material", wastage:"＋ Record Wastage",
      stock:"＋ Stock Entry", bom:"＋ Create BOM", mrp:"＋ Run MRP",
      procurement:"＋ Create Purchase Order", equipment:"＋ Register Equipment",
      assets:"＋ Register Asset", maintenance:"＋ Create Report",
      labor:"＋ Record Attendance", accounts:"＋ New Entry",
      vendors:"＋ Add Party", reports:"＋ Export Report"
    };

    document.querySelectorAll(".nav-group-toggle").forEach(toggle => {
      toggle.addEventListener("click", () => {
        const wasExpanded = toggle.getAttribute("aria-expanded") === "true";
        document.querySelectorAll(".nav-group-toggle").forEach(other => {
          other.setAttribute("aria-expanded", "false");
          document.getElementById(other.getAttribute("aria-controls")).hidden = true;
        });
        if (!wasExpanded) {
          toggle.setAttribute("aria-expanded", "true");
          document.getElementById(toggle.getAttribute("aria-controls")).hidden = false;
        }
      });
    });

    document.querySelectorAll(".nav-item").forEach(item => {
      item.addEventListener("click", () => {
        document.querySelectorAll(".nav-item").forEach(i => i.classList.remove("active"));
        item.classList.add("active");
        document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
        document.getElementById(item.dataset.page).classList.add("active");
        document.getElementById("pageTitle").textContent = titles[item.dataset.page];
        document.getElementById("addBtn").textContent = addLabels[item.dataset.page];
        document.getElementById("sidebar").classList.remove("open");
      });
    });

    document.querySelectorAll("[data-go]").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelector('.nav-item[data-page="' + btn.dataset.go + '"]').click();
      });
    });

    const modal = document.getElementById("modal");
    const modalTitle = document.getElementById("modalTitle");
    const entryForm = document.getElementById("entryForm");
    const entryFields = document.getElementById("entryFields");
    const inventoryBody = document.getElementById("materialInventory");
    const storagePrefix = "buildcore.records.";
    let activeModule = null;

    const constructionTypes = [
      {name:"Residential",summary:"Homes, apartments, villas, and housing communities.",needs:["Land, zoning, permits, and utility connections","Architectural, structural, and MEP coordination","BOQ/BOM, material procurement, and subcontractors","Inspections, safety, handover, and defects tracking"]},
      {name:"Commercial & Retail",summary:"Offices, shopping centres, hotels, and mixed-use buildings.",needs:["Tenant or operator requirements and fit-out packages","Fire/life-safety, accessibility, and local approvals","HVAC, lifts, electrical, security, and IT coordination","Commissioning, occupancy, and handover documentation"]},
      {name:"Industrial & Manufacturing",summary:"Factories, process plants, workshops, and production facilities.",needs:["Process layout, equipment interfaces, and utility loads","HSE plans, permits to work, and specialist contractors","Long-lead equipment, installation, and commissioning","Quality inspections, testing, and operational handover"]},
      {name:"Warehousing & Logistics",summary:"Warehouses, distribution centres, cold stores, and fulfilment facilities.",needs:["Racking and equipment layouts with clear floor loading","Docks, yard circulation, fire systems, and access controls","Power, lighting, refrigeration, and backup systems","Phased installation, safety checks, and operational readiness"]},
      {name:"Roads & Highways",summary:"Local roads, highways, pavements, and transport corridors.",needs:["Route survey, right-of-way, traffic, and environmental plans","Earthworks, drainage, pavement layers, and material testing","Traffic management, plant scheduling, and daily quantity logs","Utility coordination, safety inspections, and as-built records"]},
      {name:"Bridges & Tunnels",summary:"Bridges, flyovers, tunnels, retaining structures, and major crossings.",needs:["Geotechnical, structural, and temporary-works coordination","Specialist materials, lifting plans, and equipment allocation","Staged inspections, testing, and traceable quality records","Traffic or waterway controls, safety, and asset handover"]},
      {name:"Rail & Transit",summary:"Railways, stations, depots, metro, and public-transit systems.",needs:["Track alignment, interfaces, possessions, and access planning","Civil, signalling, power, communications, and systems integration","Rail safety, permits, testing, and commissioning evidence","Phased handover aligned to operating requirements"]},
      {name:"Airports & Aviation",summary:"Airports, terminals, runways, hangars, and aviation support facilities.",needs:["Airside access controls and operational phasing","Runway/apron works, specialist pavement, and lighting systems","Security, baggage, fire, MEP, and systems integration","Testing, approvals, and carefully staged operational handover"]},
      {name:"Ports & Marine",summary:"Ports, harbours, jetties, coastal protection, and marine facilities.",needs:["Marine surveys, geotechnical data, and environmental controls","Marine plant, vessel windows, weather, and access planning","Dredging, concrete/steel durability, and underwater inspections","Navigation safety, quality records, and asset commissioning"]},
      {name:"Water & Wastewater",summary:"Water supply, treatment plants, sewerage, drainage, and flood-control works.",needs:["Hydraulic process design, permits, and utility interfaces","Pipelines, pumps, tanks, treatment equipment, and materials traceability","Pressure, leakage, water-quality, and process-performance testing","Operator training, commissioning, and maintenance plans"]},
      {name:"Power & Renewable Energy",summary:"Power stations, substations, transmission, solar, wind, and storage projects.",needs:["Grid connection, land access, and environmental approvals","Electrical/civil interfaces, equipment procurement, and lifting plans","Electrical safety, testing, protection, and commissioning","Generation handover, warranties, and asset maintenance schedules"]},
      {name:"Institutional & Healthcare",summary:"Schools, universities, hospitals, laboratories, and civic facilities.",needs:["User requirements, accessibility, and authority approvals","Specialist rooms, medical/lab equipment, and infection controls where relevant","Fire, HVAC, backup power, plumbing, and life-safety systems","Testing, training, asset registers, and phased occupancy handover"]},
      {name:"Renovation & Fit-Out",summary:"Building upgrades, interiors, retrofits, restoration, and occupied-site works.",needs:["Existing-condition surveys, scope validation, and change control","Occupied-site phasing, protection, permits, and disposal tracking","Long-lead finishes, samples, approvals, and trade coordination","Snagging, warranty tracking, and handover of updated records"]},
      {name:"Site Development & Demolition",summary:"Site clearance, earthworks, land development, and controlled demolition.",needs:["Boundary/utilities surveys, permits, and hazardous-material checks","Demolition method statements, exclusion zones, and safety monitoring","Earthworks quantities, haulage, waste segregation, and disposal tickets","Environmental controls, inspections, and site-ready handover"]}
    ];

    function constructionTypeNames() {
      return constructionTypes.map(type => type.name);
    }

    const projectStatuses = ["Not Started","In Progress","On Hold","Completed"];

    function projectOptions() {
      return Array.from(document.getElementById("projectTable").rows).map(row => ({
        value:row.dataset.projectId,
        label:row.cells[0].textContent.trim()
      }));
    }

    const moduleConfigs = {
      project: {
        storageKey:"projects", tableId:"projectTable", prefix:"PRJ",
        fields:[
          {key:"name",label:"Project name",type:"text",required:true},
          {key:"client",label:"Client",type:"text",required:true},
          {key:"type",label:"Construction type",type:"select",options:constructionTypeNames,required:true},
          {key:"location",label:"Location",type:"text",required:true},
          {key:"budget",label:"Budget (₹)",type:"number",min:"0",step:"any",required:true},
          {key:"startDate",label:"Start date",type:"date",required:true},
          {key:"status",label:"Project status",type:"select",options:projectStatuses,required:true},
          {key:"progress",label:"Progress (%)",type:"number",min:"0",max:"100",step:"1",value:"0",required:true},
          {key:"description",label:"Project scope / notes",type:"textarea",placeholder:"Describe the project scope and key requirements"}
        ],
        columns:[
          {key:"name",bold:true},{key:"client"},{key:"location"},{key:"type"},
          {key:"budgetText"},{key:"progress"},{key:"status",badge:true},{action:"Update"}
        ],
        create(values) {
          const progress = values.status === "Completed" ? 100 :
            values.status === "Not Started" ? 0 : Number(values.progress);
          return Object.assign({}, values, {
            recordId:this.prefix + "-" + Date.now(),
            budgetText:formatCurrency(values.budget),
            progress:progress + "%"
          });
        }
      },
      wastage: {
        storageKey:"wastage", tableId:"wastageRecords", prefix:"MW",
        fields:[
          {key:"material",label:"Material",type:"select",options:materialNames,required:true},
          {key:"project",label:"Project",type:"text",required:true},
          {key:"quantity",label:"Wasted quantity",type:"number",min:"0.01",step:"any",required:true},
          {key:"unit",label:"Unit",type:"select",options:["Bags","kg","Tonnes","Cubic m"],required:true},
          {key:"unitCost",label:"Cost per unit (₹)",type:"number",min:"0",step:"any",required:true},
          {key:"reason",label:"Reason",type:"text",required:true},
          {key:"status",label:"Status",type:"select",options:["Investigating","Reviewed","Approved"],required:true}
        ],
        columns:[
          {key:"recordId",bold:true},{key:"material"},{key:"project"},
          {key:"quantityText"},{key:"costText"},{key:"reason"},{key:"status",badge:true}
        ],
        create(values) {
          const cost = Number(values.quantity) * Number(values.unitCost);
          return Object.assign({}, values, {
            recordId:this.prefix + "-" + Date.now(),
            quantityText:values.quantity + " " + values.unit,
            costText:formatCurrency(cost)
          });
        }
      },
      stock: {
        storageKey:"stock", tableId:"stockRecords", prefix:"ST",
        fields:[
          {key:"type",label:"Movement type",type:"select",options:["Stock In","Stock Out"],required:true},
          {key:"material",label:"Material",type:"select",options:materialNames,required:true},
          {key:"quantity",label:"Quantity",type:"number",min:"0.01",step:"any",required:true},
          {key:"unit",label:"Unit",type:"select",options:["Bags","Tonnes","Cubic m"],required:true},
          {key:"location",label:"Store / Site",type:"text",required:true},
          {key:"date",label:"Date",type:"date",required:true}
        ],
        columns:[
          {key:"recordId",bold:true},{key:"type"},{key:"material"},
          {key:"quantityText"},{key:"location"},{key:"dateText"},{key:"status",badge:true}
        ],
        create(values) {
          const status = values.type === "Stock In" ? "Received" : "Issued";
          return Object.assign({}, values, {
            recordId:this.prefix + "-" + Date.now(),
            quantityText:values.quantity + " " + values.unit,
            dateText:formatDate(values.date),
            status
          });
        }
      },
      bom: {
        storageKey:"bom", tableId:"bomRecords", prefix:"BOM",
        fields:[
          {key:"workItem",label:"Product / Work Item",type:"text",required:true},
          {key:"project",label:"Project",type:"text",required:true},
          {key:"components",label:"Components (one material and quantity per line)",type:"textarea",placeholder:"Cement: 120 bags\nSteel: 2 tonnes",required:true},
          {key:"cost",label:"Estimated cost (₹)",type:"number",min:"0",step:"any",required:true},
          {key:"revision",label:"Revision",type:"number",min:"1",step:"1",value:"1",required:true},
          {key:"status",label:"Status",type:"select",options:["In Review","Approved"],required:true}
        ],
        columns:[
          {key:"recordId",bold:true},{key:"workItem"},{key:"project"},
          {key:"componentsText"},{key:"costText"},{key:"revisionText"},{key:"status",badge:true}
        ],
        create(values) {
          const componentCount = values.components.split(/\r?\n/).filter(line => line.trim()).length;
          return Object.assign({}, values, {
            recordId:this.prefix + "-" + Date.now(),
            componentsText:componentCount + " items",
            costText:formatCurrency(values.cost),
            revisionText:"Rev " + values.revision
          });
        }
      },
      mrp: {
        storageKey:"mrp", tableId:"mrpRecords", prefix:"MRP",
        fields:[
          {key:"material",label:"Material",type:"select",options:materialNames,required:true},
          {key:"requiredDate",label:"Required date",type:"date",required:true},
          {key:"requiredQuantity",label:"Required quantity",type:"number",min:"0.01",step:"any",required:true},
          {key:"availableQuantity",label:"Available quantity",type:"number",min:"0",step:"any",required:true},
          {key:"unit",label:"Unit",type:"select",options:["Bags","Tonnes","Cubic m"],required:true}
        ],
        columns:[
          {key:"material"},{key:"dateText"},{key:"requiredText"},
          {key:"availableText"},{key:"shortageText"},{key:"action"},{key:"status",badge:true}
        ],
        create(values) {
          const required = Number(values.requiredQuantity);
          const available = Number(values.availableQuantity);
          const shortage = Math.max(0, required - available);
          return Object.assign({}, values, {
            recordId:this.prefix + "-" + Date.now(),
            dateText:formatDate(values.requiredDate),
            requiredText:values.requiredQuantity + " " + values.unit,
            availableText:values.availableQuantity + " " + values.unit,
            shortageText:shortage ? shortage + " " + values.unit : "—",
            action:shortage ? "Purchase Requisition" : "Reserve stock",
            status:shortage ? "Action Needed" : "Available"
          });
        }
      },
      labor: {
        storageKey:"attendance", tableId:"attendanceRecords", prefix:"ATT",
        fields:[
          {key:"name",label:"Worker / staff name",type:"text",required:true},
          {key:"attendanceType",label:"Attendance type",type:"select",options:["Worker","Staff","Contractor"],required:true},
          {key:"trade",label:"Trade / role",type:"select",options:["Mason","Carpenter","Welder","Electrician","Operator","Site Engineer","Other"],required:true},
          {key:"project",label:"Project / site",type:"text",required:true},
          {key:"date",label:"Attendance date",type:"date",required:true},
          {key:"shift",label:"Shift",type:"select",options:["Day","Night"],required:true},
          {key:"checkIn",label:"Check-in time",type:"time"},
          {key:"checkOut",label:"Check-out time",type:"time"},
          {key:"leaveReason",label:"Leave reason (if applicable)",type:"text"},
          {key:"status",label:"Attendance status",type:"select",options:["Present","Absent","Half Day","Leave","Overtime"],required:true}
        ],
        columns:[
          {key:"name",bold:true},{key:"attendanceType"},{key:"trade"},{key:"project"},
          {key:"dateText"},{key:"shift"},{key:"checkInText"},{key:"checkOutText"},
          {key:"hoursText"},{key:"leaveReasonText"},{key:"status",badge:true}
        ],
        create(values) {
          let hours = 0;
          if (values.checkIn && values.checkOut && !["Absent","Leave"].includes(values.status)) {
            const [inHours,inMinutes] = values.checkIn.split(":").map(Number);
            const [outHours,outMinutes] = values.checkOut.split(":").map(Number);
            let minutes = outHours * 60 + outMinutes - (inHours * 60 + inMinutes);
            if (minutes < 0) minutes += 24 * 60;
            hours = Number((minutes / 60).toFixed(1));
          }
          return Object.assign({}, values, {
            recordId:this.prefix + "-" + Date.now(),
            dateText:formatDate(values.date),
            checkInText:values.checkIn || "—",
            checkOutText:values.checkOut || "—",
            hoursText:hours.toFixed(1),
            leaveReasonText:values.leaveReason.trim() || "—"
          });
        }
      },
      assets: {
        storageKey:"assets", tableId:"assetRecords", prefix:"AST",
        fields:[
          {key:"name",label:"Asset name",type:"text",required:true},
          {key:"category",label:"Category",type:"select",options:["Plant & Machinery","Vehicles","IT Equipment","Other"],required:true},
          {key:"location",label:"Location",type:"text",required:true},
          {key:"purchaseValue",label:"Purchase value (₹)",type:"number",min:"0",step:"any",required:true},
          {key:"condition",label:"Condition",type:"select",options:["Excellent","Good","Fair","Poor"],required:true},
          {key:"status",label:"Status",type:"select",options:["Operational","Maintenance","Retired"],required:true}
        ],
        columns:[
          {key:"name"},{key:"recordId",bold:true},{key:"category"},{key:"location"},
          {key:"valueText"},{key:"condition"},{key:"status",badge:true}
        ],
        create(values) {
          return Object.assign({}, values, {
            recordId:this.prefix + "-" + Date.now(),
            valueText:formatCurrency(values.purchaseValue)
          });
        }
      },
      maintenance: {
        storageKey:"maintenance", tableId:"maintenanceRecords", prefix:"MR",
        fields:[
          {key:"asset",label:"Asset / Equipment",type:"text",required:true},
          {key:"type",label:"Maintenance type",type:"select",options:["Preventive","Breakdown","Inspection"],required:true},
          {key:"reportedBy",label:"Reported by",type:"text",required:true},
          {key:"scheduledDate",label:"Scheduled date",type:"date",required:true},
          {key:"cost",label:"Estimated cost (₹)",type:"number",min:"0",step:"any",required:true},
          {key:"status",label:"Status",type:"select",options:["Open","In Progress","Completed","Overdue"],required:true}
        ],
        columns:[
          {key:"recordId",bold:true},{key:"asset"},{key:"type"},{key:"reportedBy"},
          {key:"dateText"},{key:"costText"},{key:"status",badge:true}
        ],
        create(values) {
          return Object.assign({}, values, {
            recordId:this.prefix + "-" + Date.now(),
            dateText:formatDate(values.scheduledDate),
            costText:formatCurrency(values.cost)
          });
        }
      }
    };

    function materialNames() {
      return Array.from(inventoryBody.rows).map(row => row.cells[0].textContent.trim());
    }

    function formatCurrency(value) {
      return "₹" + new Intl.NumberFormat("en-IN", {maximumFractionDigits:2}).format(Number(value));
    }

    function formatDate(value) {
      if (!value) return "";
      return new Date(value + "T00:00:00").toLocaleDateString("en-IN", {
        day:"2-digit", month:"short", year:"numeric"
      });
    }

    function downloadCsv(filename, headers, rows) {
      const csv = [headers].concat(rows).map(row =>
        row.map(value => {
          const text = String(value == null ? "" : value);
          const safeText = /^[\t\r ]*[=+\-@]/.test(text) ? "'" + text : text;
          return '"' + safeText.replace(/"/g, '""') + '"';
        }).join(",")
      ).join("\r\n");
      const blob = new Blob(["\uFEFF" + csv], {type:"text/csv;charset=utf-8"});
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }

    function showToast(message) {
      const toast = document.getElementById("toast");
      toast.textContent = message;
      toast.classList.add("show");
      setTimeout(() => toast.classList.remove("show"), 2600);
    }

    function normalizeProjectStatus(status) {
      if (status === "Planning") return "Not Started";
      if (status === "On Track" || status === "Delayed") return "In Progress";
      return projectStatuses.includes(status) ? status : "Not Started";
    }

    function renderRecord(config, record) {
      if (config.storageKey === "projects") {
        record.status = normalizeProjectStatus(record.status);
        if (record.status === "Not Started") record.progress = "0%";
        if (record.status === "Completed") record.progress = "100%";
      }
      const row = document.createElement("tr");
      config.columns.forEach(column => {
        const cell = document.createElement("td");
        const value = record[column.key] == null ? "" : record[column.key];
        if (column.action) {
          const button = document.createElement("button");
          button.className = "btn btn-outline project-status-btn";
          button.type = "button";
          button.textContent = column.action;
          button.setAttribute("aria-label", "Update status for " + record.name);
          cell.appendChild(button);
        } else if (column.badge) {
          const badge = document.createElement("span");
          badge.className = "badge " + badgeClass(value);
          badge.textContent = value;
          cell.appendChild(badge);
        } else if (column.bold) {
          const strong = document.createElement("strong");
          strong.textContent = value;
          cell.appendChild(strong);
        } else {
          cell.textContent = value;
        }
        row.appendChild(cell);
      });
      if (config.storageKey === "projects") {
        row.dataset.projectId = record.recordId;
        row.dataset.projectStatus = record.status;
        row.dataset.startDate = record.startDate;
      }
      document.getElementById(config.tableId).prepend(row);
    }

    function badgeClass(value) {
      const status = String(value).toLowerCase();
      if (status.includes("critical") || status.includes("overdue") || status.includes("investigat")) return "badge-red";
      if (status === "in progress" || status === "completed" || status === "approved" || status === "operational") return "badge-green";
      if (status === "on hold") return "badge-yellow";
      if (status.includes("review") || status.includes("progress") || status.includes("transit") || status.includes("needed")) return "badge-yellow";
      if (status.includes("available") || status.includes("approved") || status.includes("received") || status.includes("completed") || status.includes("operational")) return "badge-green";
      return "badge-blue";
    }

    function setProjectRowState(row, state) {
      const progress = state.status === "Completed" ? 100 :
        state.status === "Not Started" ? 0 : Number(state.progress);
      row.dataset.projectStatus = state.status;
      row.dataset.startDate = state.startDate || "";
      row.cells[5].textContent = progress + "%";
      let badge = row.cells[6].querySelector(".badge");
      if (!badge) {
        badge = document.createElement("span");
        row.cells[6].replaceChildren(badge);
      }
      badge.className = "badge " + badgeClass(state.status);
      badge.textContent = state.status;
    }

    function applyProjectStatusOverrides() {
      const saved = localStorage.getItem(storagePrefix + "project-status");
      if (!saved) return;
      const overrides = JSON.parse(saved);
      Object.keys(overrides).forEach(projectId => {
        const row = Array.from(document.getElementById("projectTable").rows)
          .find(item => item.dataset.projectId === projectId);
        if (row) setProjectRowState(row, overrides[projectId]);
      });
    }

    function saveProjectStatus(values) {
      const row = Array.from(document.getElementById("projectTable").rows)
        .find(item => item.dataset.projectId === values.projectId);
      if (!row) {
        showToast("Select a project to update.");
        return false;
      }
      let progress = Number(values.progress);
      if (!Number.isFinite(progress) || progress < 0 || progress > 100) {
        showToast("Progress must be between 0 and 100.");
        return false;
      }
      if (values.status === "Completed") progress = 100;
      if (values.status === "Not Started") progress = 0;
      const state = {status:values.status,progress,startDate:values.startDate};
      try {
        const overrides = JSON.parse(localStorage.getItem(storagePrefix + "project-status") || "{}");
        overrides[values.projectId] = state;
        localStorage.setItem(storagePrefix + "project-status", JSON.stringify(overrides));
      } catch (error) {
        console.error("Could not save project status.", error);
        showToast("Could not save project status. Check browser storage.");
        return false;
      }
      setProjectRowState(row, state);
      updateProjectCount();
      updateProjectMetrics();
      filterProjectRows();
      return true;
    }

    function parseCurrency(value) {
      const text = String(value);
      const amount = Number(text.replace(/[^\d.]/g, ""));
      if (text.toLowerCase().includes("crore")) return amount * 10000000;
      if (text.toLowerCase().includes("cr")) return amount * 10000000;
      if (text.toLowerCase().includes("lakh")) return amount * 100000;
      return amount || 0;
    }

    function updateProjectMetrics() {
      const counts = {inProgress:0, startingSoon:0, notStarted:0, onHold:0, completed:0};
      const today = new Date();
      today.setHours(0,0,0,0);
      const soon = new Date(today);
      soon.setDate(soon.getDate() + 30);
      const toIso = date => [
        date.getFullYear(),
        String(date.getMonth() + 1).padStart(2, "0"),
        String(date.getDate()).padStart(2, "0")
      ].join("-");
      const todayIso = toIso(today);
      const soonIso = toIso(soon);

      Array.from(document.getElementById("projectTable").rows).forEach(row => {
        const status = row.dataset.projectStatus;
        if (status === "In Progress") counts.inProgress++;
        else if (status === "On Hold") counts.onHold++;
        else if (status === "Completed") counts.completed++;
        else if (status === "Not Started") {
          const startDate = row.dataset.startDate;
          if (startDate && startDate >= todayIso && startDate <= soonIso) counts.startingSoon++;
          else counts.notStarted++;
        }
      });

      document.getElementById("projectInProgressCount").textContent = counts.inProgress;
      document.getElementById("projectStartingSoonCount").textContent = counts.startingSoon;
      document.getElementById("projectNotStartedCount").textContent = counts.notStarted;
      document.getElementById("projectOnHoldCount").textContent = counts.onHold;
      document.getElementById("projectCompletedCount").textContent = counts.completed;
    }

    function updateInventoryStatus(row) {
      const quantity = Number(row.cells[2].textContent.replace(/,/g, ""));
      const available = Number(row.cells[4].textContent.replace(/,/g, ""));
      const ratio = quantity > 0 ? available / quantity : 0;
      const status = available <= 0 || ratio <= .1 ? "Critical" : ratio <= .25 ? "Low Stock" : "Available";
      let badge = row.cells[5].querySelector(".badge");
      if (!badge) {
        badge = document.createElement("span");
        row.cells[5].replaceChildren(badge);
      }
      badge.className = "badge " + badgeClass(status);
      badge.textContent = status;
    }

    function updateModuleMetrics() {
      const inventoryRows = Array.from(inventoryBody.rows);
      document.getElementById("inventoryItemCount").textContent = inventoryRows.length;
      document.getElementById("lowStockCount").textContent = inventoryRows.filter(row =>
        /low stock|critical/i.test(row.cells[5].textContent)
      ).length;

      const wastageRows = Array.from(document.getElementById("wastageRecords").rows);
      const wastageCost = wastageRows.reduce((total, row) => total + parseCurrency(row.cells[4].textContent), 0);
      document.getElementById("wastageCostTotal").textContent = formatCurrency(wastageCost);
      document.getElementById("wastageRecordCount").textContent = wastageRows.length;
      document.getElementById("wastageReviewCount").textContent = wastageRows.filter(row =>
        row.cells[6].textContent.trim().toLowerCase() !== "approved"
      ).length;

      const stockRows = Array.from(document.getElementById("stockRecords").rows);
      document.getElementById("stockInCount").textContent = stockRows.filter(row => row.cells[1].textContent.trim() === "Stock In").length;
      document.getElementById("stockOutCount").textContent = stockRows.filter(row => row.cells[1].textContent.trim() === "Stock Out").length;
      document.getElementById("stockTransferCount").textContent = stockRows.filter(row => row.cells[1].textContent.trim() === "Transfer").length;

      const bomRows = Array.from(document.getElementById("bomRecords").rows);
      document.getElementById("bomCount").textContent = bomRows.length + " BOMs";

      const mrpRows = Array.from(document.getElementById("mrpRecords").rows);
      const shortages = mrpRows.filter(row => row.cells[4].textContent.trim() !== "—");
      document.getElementById("mrpRequirementCount").textContent = mrpRows.length;
      document.getElementById("mrpShortageCount").textContent = shortages.length;
      document.getElementById("mrpActionCount").textContent = shortages.length;
      document.getElementById("mrpAvailableCount").textContent = mrpRows.length - shortages.length;

      const assetRows = Array.from(document.getElementById("assetRecords").rows);
      document.getElementById("assetCount").textContent = assetRows.length;
      document.getElementById("assetValue").textContent = formatCurrency(assetRows.reduce((total, row) => total + parseCurrency(row.cells[4].textContent), 0));
      document.getElementById("operationalAssetCount").textContent = assetRows.filter(row => row.cells[6].textContent.trim() === "Operational").length;
      document.getElementById("maintenanceAssetCount").textContent = assetRows.filter(row => row.cells[6].textContent.trim() === "Maintenance").length;

      const maintenanceRows = Array.from(document.getElementById("maintenanceRecords").rows);
      document.getElementById("maintenanceOpenCount").textContent = maintenanceRows.filter(row =>
        ["open","in progress","overdue"].includes(row.cells[6].textContent.trim().toLowerCase())
      ).length;
      document.getElementById("maintenanceCompletedCount").textContent = maintenanceRows.filter(row =>
        row.cells[6].textContent.trim().toLowerCase() === "completed"
      ).length;
      document.getElementById("maintenanceOverdueCount").textContent = maintenanceRows.filter(row =>
        row.cells[6].textContent.trim().toLowerCase() === "overdue"
      ).length;
      document.getElementById("maintenanceReportCount").textContent = maintenanceRows.length;

      const attendanceRows = Array.from(document.getElementById("attendanceRecords").rows);
      document.getElementById("attendanceRecordCount").textContent = attendanceRows.length;
      document.getElementById("attendancePresentCount").textContent = attendanceRows.filter(row =>
        ["present","half day","overtime"].includes(row.cells[10].textContent.trim().toLowerCase())
      ).length;
      document.getElementById("attendanceAbsentCount").textContent = attendanceRows.filter(row =>
        ["absent","leave"].includes(row.cells[10].textContent.trim().toLowerCase())
      ).length;
      document.getElementById("attendanceHoursTotal").textContent = attendanceRows.reduce((total,row) =>
        total + (Number(row.cells[8].textContent) || 0), 0
      ).toFixed(1);
    }

    function renderSavedRecords() {
      Object.keys(moduleConfigs).forEach(key => {
        const config = moduleConfigs[key];
        const saved = localStorage.getItem(storagePrefix + config.storageKey);
        if (!saved) return;
        const records = JSON.parse(saved);
        if (!Array.isArray(records)) throw new Error("Saved " + key + " records are not a list.");
        records.forEach(record => renderRecord(config, record));
      });
    }

    function renderConstructionTypes() {
      const grid = document.getElementById("constructionTypeGrid");
      constructionTypes.forEach(type => {
        const card = document.createElement("article");
        card.className = "type-card";
        const heading = document.createElement("h3");
        heading.textContent = type.name;
        const summary = document.createElement("p");
        summary.textContent = type.summary;
        const list = document.createElement("ul");
        type.needs.forEach(need => {
          const item = document.createElement("li");
          item.textContent = need;
          list.appendChild(item);
        });
        card.append(heading, summary, list);
        grid.appendChild(card);
      });
    }

    function renderProjectNeeds(typeName) {
      const type = constructionTypes.find(item => item.name === typeName);
      const panel = document.createElement("div");
      panel.className = "form-group";
      panel.style.gridColumn = "1 / -1";
      const label = document.createElement("label");
      label.textContent = "Suggested workflows and requirements";
      const list = document.createElement("ul");
      list.className = "needs-list";
      if (type) {
        type.needs.forEach(need => {
          const item = document.createElement("li");
          item.textContent = need;
          list.appendChild(item);
        });
      }
      panel.append(label, list);
      const previousPanel = entryFields.querySelector(".project-needs");
      if (previousPanel) previousPanel.remove();
      panel.classList.add("project-needs");
      entryFields.appendChild(panel);
    }

    function updateProjectCount() {
      document.getElementById("projectCount").textContent =
        document.getElementById("projectTable").rows.length + " projects";
    }

    function filterProjectRows() {
      const query = document.querySelector("#projects .search").value.trim().toLowerCase();
      const status = document.getElementById("projectStatusFilter").value;
      Array.from(document.getElementById("projectTable").rows).forEach(row => {
        const matchesQuery = row.textContent.toLowerCase().includes(query);
        const matchesStatus = status === "All statuses" || row.dataset.projectStatus === status;
        row.hidden = !matchesQuery || !matchesStatus;
      });
    }

    function filterAttendanceRows() {
      const query = document.querySelector("#labor .search").value.trim().toLowerCase();
      const selectedView = document.querySelector("#attendanceTabs button.active").dataset.attendanceView;
      Array.from(document.getElementById("attendanceRecords").rows).forEach(row => {
        const status = row.cells[10].textContent.trim();
        const matchesView = selectedView === "all" || status === selectedView;
        const matchesQuery = row.textContent.toLowerCase().includes(query);
        row.hidden = !matchesView || !matchesQuery;
      });
    }

    function renderInventoryBalances() {
      const saved = localStorage.getItem(storagePrefix + "stock-balances");
      if (!saved) return;
      const balances = JSON.parse(saved);
      Object.keys(balances).forEach(material => {
        const row = Array.from(inventoryBody.rows).find(item => item.cells[0].textContent.trim() === material);
        if (!row) return;
        row.cells[2].textContent = balances[material].quantity;
        row.cells[4].textContent = balances[material].available;
      });
    }

    function renderFields(fields, values) {
      entryFields.replaceChildren();
      fields.forEach(field => {
        const group = document.createElement("div");
        group.className = "form-group";
        const label = document.createElement("label");
        label.htmlFor = "entry-" + field.key;
        label.textContent = field.label;
        const elementType = field.type === "select" || field.type === "textarea" ? field.type : "input";
        const input = document.createElement(elementType);
        input.id = label.htmlFor;
        input.name = field.key;
        if (field.type !== "select" && field.type !== "textarea") input.type = field.type;
        if (field.required) input.required = true;
        if (field.min != null) input.min = field.min;
        if (field.max != null) input.max = field.max;
        if (field.step != null) input.step = field.step;
        if (field.placeholder) input.placeholder = field.placeholder;
        if (field.type === "select") {
          const options = typeof field.options === "function" ? field.options() : field.options;
          options.forEach(optionValue => {
            const option = document.createElement("option");
            option.value = typeof optionValue === "object" ? optionValue.value : optionValue;
            option.textContent = typeof optionValue === "object" ? optionValue.label : optionValue;
            input.appendChild(option);
          });
        }
        const selectedValue = values[field.key] != null ? values[field.key] : field.value;
        if (selectedValue != null) input.value = selectedValue;
        group.append(label, input);
        entryFields.appendChild(group);
      });
    }

    function openModal(title, moduleKey) {
      activeModule = moduleKey || (/project/i.test(title) ? "project" : null);
      modalTitle.textContent = title;
      const config = activeModule && moduleConfigs[activeModule];
      if (activeModule === "projectUpdate") {
        renderFields([
          {key:"projectId",label:"Project",type:"select",options:projectOptions,required:true},
          {key:"status",label:"Status",type:"select",options:projectStatuses,required:true},
          {key:"progress",label:"Progress (%)",type:"number",min:"0",max:"100",step:"1",required:true},
          {key:"startDate",label:"Planned start date",type:"date"}
        ], {});
      } else if (config) {
        renderFields(config.fields, {});
        if (activeModule === "project") {
          const typeField = entryFields.querySelector('[name="type"]');
          renderProjectNeeds(typeField.value);
          typeField.addEventListener("change", () => renderProjectNeeds(typeField.value));
        }
        if (activeModule === "labor") {
          const selectedView = document.querySelector("#attendanceTabs button.active").dataset.attendanceView;
          if (selectedView !== "all") entryFields.querySelector('[name="status"]').value = selectedView;
        }
        if (activeModule === "stock" && title === "Stock Issue") {
          entryFields.querySelector('[name="type"]').value = "Stock Out";
        }
        if (activeModule === "wastage" || activeModule === "stock" || activeModule === "mrp") {
          const materialField = entryFields.querySelector('[name="material"]');
          const unitField = entryFields.querySelector('[name="unit"]');
          const availableField = entryFields.querySelector('[name="availableQuantity"]');
          if (materialField && unitField) {
            const syncMaterial = () => {
              const row = Array.from(inventoryBody.rows).find(item => item.cells[0].textContent.trim() === materialField.value);
              if (!row) return;
              const unit = row.cells[3].textContent.trim();
              if (Array.from(unitField.options).some(option => option.value === unit)) unitField.value = unit;
              if (availableField) availableField.value = row.cells[4].textContent.trim().replace(/,/g, "");
            };
            materialField.addEventListener("change", syncMaterial);
            syncMaterial();
          }
        }
      } else {
        renderFields([
          {key:"name",label:"Name",type:"text",required:true},
          {key:"type",label:"Type",type:"select",options:["Commercial","Residential","Industrial","Infrastructure"],required:true},
          {key:"location",label:"Location",type:"text"},
          {key:"date",label:"Start Date",type:"date"},
          {key:"description",label:"Description",type:"text"}
        ], {});
      }
      modal.classList.add("open");
    }
    function closeModal() { modal.classList.remove("open"); }
    document.getElementById("addBtn").addEventListener("click", () => {
      const activePage = document.querySelector(".page.active").id;
      const title = document.getElementById("addBtn").textContent.replace(/^[＋⇄]\s*/, "");
      const moduleKey = moduleConfigs[activePage] ? activePage : (/project/i.test(title) ? "project" : null);
      openModal(title, moduleKey);
    });
    document.querySelectorAll("#addTaskBtn,#addMaterialBtn,#addPOBtn").forEach(btn => {
      btn.addEventListener("click", () => openModal(btn.textContent.replace("＋ ","")));
    });
    document.querySelectorAll(".add-entry").forEach(btn => {
      btn.addEventListener("click", () => openModal(btn.dataset.title, btn.closest(".page").id));
    });
    document.getElementById("projectTable").addEventListener("click", event => {
      const button = event.target.closest(".project-status-btn");
      if (!button) return;
      const row = button.closest("tr");
      openModal("Update Project Status", "projectUpdate");
      entryFields.querySelector('[name="projectId"]').value = row.dataset.projectId;
      entryFields.querySelector('[name="status"]').value = row.dataset.projectStatus;
      entryFields.querySelector('[name="progress"]').value = row.cells[5].textContent.replace("%", "");
      entryFields.querySelector('[name="startDate"]').value = row.dataset.startDate || "";
    });
    document.getElementById("createRequisitionBtn").addEventListener("click", () => {
      const rows = Array.from(document.getElementById("mrpRecords").rows)
        .map(row => Array.from(row.cells).map(cell => cell.textContent.trim()))
        .filter(cells => cells[4] && cells[4] !== "—" && cells[5] === "Purchase Requisition")
        .map(cells => [cells[0], cells[1], cells[4]]);
      if (!rows.length) {
        showToast("No material shortages to requisition.");
        return;
      }
      downloadCsv("material-purchase-requisition.csv", ["Material","Required Date","Shortage"], rows);
      showToast("Purchase requisition exported.");
    });
    document.getElementById("exportMaintenanceBtn").addEventListener("click", () => {
      const rows = Array.from(document.getElementById("maintenanceRecords").rows)
        .map(row => Array.from(row.cells).map(cell => cell.textContent.trim()));
      downloadCsv("maintenance-report.csv",
        ["Report","Asset / Equipment","Type","Reported By","Scheduled Date","Cost","Status"], rows);
      showToast("Maintenance report exported.");
    });
    document.getElementById("closeModal").addEventListener("click", closeModal);
    document.getElementById("cancelModal").addEventListener("click", closeModal);
    modal.addEventListener("click", e => { if(e.target === modal) closeModal(); });
    entryForm.addEventListener("submit", event => {
      event.preventDefault();
      if (!activeModule) {
        closeModal();
        showToast("Entry saved successfully");
        return;
      }
      if (activeModule === "projectUpdate") {
        const values = Object.fromEntries(new FormData(entryForm).entries());
        if (saveProjectStatus(values)) {
          closeModal();
          entryForm.reset();
          showToast("Project status updated.");
        }
        return;
      }
      const config = moduleConfigs[activeModule];
      const values = Object.fromEntries(new FormData(entryForm).entries());
      if (activeModule === "labor" && !["Absent","Leave"].includes(values.status) &&
          (!values.checkIn || !values.checkOut)) {
        showToast("Check-in and check-out times are required for an attended shift.");
        return;
      }
      if (activeModule === "mrp") {
        const materialRow = Array.from(inventoryBody.rows).find(row =>
          row.cells[0].textContent.trim() === values.material
        );
        if (materialRow && values.unit !== materialRow.cells[3].textContent.trim()) {
          showToast("Select the inventory unit for this material.");
          return;
        }
      }
      const record = config.create(values);
      let balanceUpdate = null;
      let balanceRow = null;

      if (activeModule === "stock" || activeModule === "wastage") {
        balanceRow = Array.from(inventoryBody.rows).find(row =>
          row.cells[0].textContent.trim() === values.material
        );
        if (balanceRow) {
          if (values.unit !== balanceRow.cells[3].textContent.trim()) {
            showToast("Select the inventory unit for this material.");
            return;
          }
          const quantity = Number(values.quantity);
          const currentTotal = Number(balanceRow.cells[2].textContent.replace(/,/g, ""));
          const currentAvailable = Number(balanceRow.cells[4].textContent.replace(/,/g, ""));
          const isStockIn = activeModule === "stock" && values.type === "Stock In";
          if (!isStockIn && quantity > currentAvailable) {
            showToast("Quantity exceeds the available stock.");
            return;
          }
          const direction = isStockIn ? 1 : -1;
          let balances;
          try {
            balances = JSON.parse(localStorage.getItem(storagePrefix + "stock-balances") || "{}");
          } catch (error) {
            console.error("Could not read inventory balances.", error);
            showToast("Saved stock balances could not be read.");
            return;
          }
          if (!balances || typeof balances !== "object" || Array.isArray(balances)) {
            showToast("Saved stock balances have an invalid format.");
            return;
          }
          balances[values.material] = {
            quantity:currentTotal + direction * quantity,
            available:currentAvailable + direction * quantity
          };
          balanceUpdate = balances;
        }
      }

      const recordsKey = storagePrefix + config.storageKey;
      const balancesKey = storagePrefix + "stock-balances";
      const priorRecords = localStorage.getItem(recordsKey);
      const priorBalances = balanceUpdate ? localStorage.getItem(balancesKey) : null;
      try {
        const records = JSON.parse(priorRecords || "[]");
        records.push(record);
        localStorage.setItem(recordsKey, JSON.stringify(records));
        if (balanceUpdate) localStorage.setItem(balancesKey, JSON.stringify(balanceUpdate));
      } catch (error) {
        try {
          if (priorRecords === null) localStorage.removeItem(recordsKey);
          else localStorage.setItem(recordsKey, priorRecords);
          if (balanceUpdate) {
            if (priorBalances === null) localStorage.removeItem(balancesKey);
            else localStorage.setItem(balancesKey, priorBalances);
          }
        } catch (rollbackError) {
          console.error("Could not roll back a partially saved record.", rollbackError);
        }
        console.error("Could not save " + activeModule + " record.", error);
        showToast("Could not save record. Check browser storage.");
        return;
      }
      if (balanceUpdate && balanceRow) {
        balanceRow.cells[2].textContent = balanceUpdate[values.material].quantity;
        balanceRow.cells[4].textContent = balanceUpdate[values.material].available;
        updateInventoryStatus(balanceRow);
      }
      renderRecord(config, record);
      if (activeModule === "project") {
        updateProjectCount();
        updateProjectMetrics();
      }
      updateModuleMetrics();
      if (activeModule === "labor") filterAttendanceRows();
      closeModal();
      entryForm.reset();
      showToast("Record saved successfully");
    });

    try {
      renderConstructionTypes();
      renderInventoryBalances();
      Array.from(inventoryBody.rows).forEach(updateInventoryStatus);
      renderSavedRecords();
      applyProjectStatusOverrides();
      updateProjectCount();
      updateProjectMetrics();
      updateModuleMetrics();
      filterAttendanceRows();
    } catch (error) {
      console.error("Could not load saved module data.", error);
      showToast("Could not load saved module data. Check browser storage.");
    }

    document.getElementById("menuBtn").addEventListener("click", () => {
      document.getElementById("sidebar").classList.toggle("open");
    });

    function checkMobile() {
      document.getElementById("menuBtn").style.display = window.innerWidth <= 760 ? "grid" : "none";
    }
    window.addEventListener("resize", checkMobile);
    checkMobile();

    document.getElementById("globalSearch").addEventListener("keydown", e => {
      if (e.key === "Enter" && e.target.value.trim()) {
        const query = e.target.value.trim().toLowerCase();
        const match = Array.from(document.querySelectorAll(".page"))
          .find(page => page.textContent.toLowerCase().includes(query));
        if (match) {
          document.querySelector('.nav-item[data-page="' + match.id + '"]').click();
          e.target.value = "";
        } else {
          showToast('No matching records for "' + e.target.value.trim() + '".');
        }
      }
    });

    document.querySelectorAll(".search:not(#globalSearch)").forEach(input => {
      input.addEventListener("input", () => {
        if (input.closest(".page").id === "projects") {
          filterProjectRows();
          return;
        }
        if (input.closest(".page").id === "labor") {
          filterAttendanceRows();
          return;
        }
        const query = input.value.trim().toLowerCase();
        const rows = input.closest(".page").querySelectorAll("tbody tr");
        rows.forEach(row => {
          row.hidden = query && !row.textContent.toLowerCase().includes(query);
        });
      });
    });

    document.getElementById("projectStatusFilter").addEventListener("change", filterProjectRows);

    document.getElementById("notificationsBtn").addEventListener("click", () => {
      showToast("Notifications are not connected in this demo workspace.");
    });

    document.querySelectorAll(".tabs-mini button").forEach(tab => {
      tab.addEventListener("click", () => {
        tab.parentElement.querySelectorAll("button").forEach(t => t.classList.remove("active"));
        tab.classList.add("active");
      });
    });

    document.querySelectorAll("#attendanceTabs button").forEach(tab => {
      tab.addEventListener("click", () => {
        document.querySelectorAll("#attendanceTabs button").forEach(button => {
          button.setAttribute("aria-selected", String(button === tab));
        });
        filterAttendanceRows();
      });
    });
  </script>
</body>
</html>