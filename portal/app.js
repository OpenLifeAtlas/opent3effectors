(function () {
  "use strict";

  const DATA = window.OT3E_DATA;
  if (!DATA) {
    document.getElementById("pillar-root").textContent = "Bundle data/ot3e_bundle.js could not be loaded.";
    return;
  }

  const MODE_LABEL = {
    pathogen_animal: "Animal pathogen",
    pathogen_plant: "Plant pathogen",
    pathogen_invertebrate: "Invertebrate pathogen",
    symbiont_mutualist: "Symbiont / mutualist",
    commensal_environmental: "Commensal / environmental",
    multi_kingdom_or_general: "Multi-kingdom / general",
  };

  const MODE_CLASS = {
    pathogen_animal: "animal",
    pathogen_plant: "plant",
    pathogen_invertebrate: "invert",
    symbiont_mutualist: "symbiont",
    commensal_environmental: "general",
    multi_kingdom_or_general: "general",
  };

  const HOST_CLASS = {
    animal: "animal",
    plant: "plant",
    symbiont: "symbiont",
    other: "general",
    unclassified: "general",
  };

  const TIER_CLASS = {
    Breakthrough: "breakthrough",
    "Major advance": "major",
    "Notable advance": "notable",
  };

  const CRIT_LABEL = {
    translocation_verified: "Translocation verified",
    host_virulence_or_symbiosis_phenotype: "Host virulence / symbiosis",
    immune_modulation_or_recognition: "Immune modulation / ETI",
    biochemical_enzymatic_activity: "Biochemical / enzymatic",
    host_target_interaction: "Host target interaction",
    experimental_structure_or_complex: "Experimental structure",
    allelic_recognition_or_specificity_series: "Allelic / specificity series",
  };

  const ROLE_LABEL = {
    first_description_effector: "First description",
    immunity_nlr_trail: "NLR / ETI trail",
    mechanism_enzymology: "Mechanism / enzymology",
    structure_complex: "Structure / complex",
    symbiosis_nodulation: "Symbiosis / nodulation",
    invertebrate_marine: "Invertebrate / marine",
    systems_resource: "Systems / resource",
    modern_primary_research: "Modern primary (2018–2026)",
  };

  const state = {
    pillar: "t3epedia",
    t3e: { view: "curated", q: "", year: "", mode: "", role: "", sort: "year_desc", cq: "", cmode: "", cera: "", cpage: 1, cpageSize: 50 },
    pre: { lifecycle: "active", q: "", mode: "", rank: "", qtier: "", sort: "rank_date" },
    ref: { q: "", mode: "", source: "", criterion: "", hasSeq: "", sort: "name_asc" },
    all: { view: "effectors", q: "", host: "", ev: "", family: "", genus: "", cluster: "", afdb: "", novelOnly: "", page: 1, pageSize: 50 },
    sim: { query: "", target: "both", maxHits: "25", minBits: "35", result: null, error: "", status: "" },
  };
  let allIndexLoading = false;
  let allIndexError = "";
  let allIndexCallbacks = [];
  let simDbLoading = false;
  let simDbError = "";
  let simDbCallbacks = [];
  let simRunToken = 0;

  const ZENODO_DOI = "10.5281/zenodo.25818213";
  const ZENODO_CONCEPT_DOI = "10.5281/zenodo.25818212";
  const ZENODO_URL = "https://doi.org/" + ZENODO_DOI;
  const ZENODO_CONCEPT_URL = "https://doi.org/" + ZENODO_CONCEPT_DOI;
  const RELEASE_VERSION = "2026.12";

  const root = document.getElementById("pillar-root");
  const drawer = document.getElementById("detail-drawer");
  const scrim = document.getElementById("drawer-scrim");
  const drawerTitle = document.getElementById("drawer-title");
  const drawerChips = document.getElementById("drawer-chips");
  const drawerBody = document.getElementById("drawer-body");

  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (v === null || v === undefined || v === false) continue;
        if (k === "className") node.className = v;
        else if (k === "textContent") node.textContent = String(v);
        else if (k.startsWith("on") && typeof v === "function") node.addEventListener(k.slice(2).toLowerCase(), v);
        else node.setAttribute(k, String(v));
      }
    }
    if (children !== undefined) {
      const list = Array.isArray(children) ? children : [children];
      for (const c of list) {
        if (c === null || c === undefined || c === false) continue;
        node.appendChild(typeof c === "string" || typeof c === "number" ? document.createTextNode(String(c)) : c);
      }
    }
    return node;
  }

  function fmt(n) {
    return typeof n === "number" ? n.toLocaleString("en-US") : String(n ?? "");
  }

  function modeChip(mode) {
    return el("span", { className: "chip " + (MODE_CLASS[mode] || "general"), textContent: MODE_LABEL[mode] || mode });
  }

  function tierChip(tier) {
    return el("span", { className: "chip " + (TIER_CLASS[tier] || "notable"), textContent: tier });
  }

  function openDrawer(title, chips, bodyNodes) {
    drawerTitle.textContent = title;
    drawerChips.replaceChildren(...(chips || []));
    drawerBody.replaceChildren(...(bodyNodes || []));
    drawer.classList.add("open");
    scrim.classList.add("open");
    drawer.setAttribute("aria-hidden", "false");
    document.getElementById("drawer-close").focus();
  }

  function closeDrawer() {
    drawer.classList.remove("open");
    scrim.classList.remove("open");
    drawer.setAttribute("aria-hidden", "true");
  }

  document.getElementById("drawer-close").addEventListener("click", closeDrawer);
  scrim.addEventListener("click", closeDrawer);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && drawer.classList.contains("open")) closeDrawer();
  });

  function initHeaderKPIs() {
    const tA = DATA.t3epedia.audit;
    const pA = DATA.t3epreprints.audit;
    const rA = DATA.reft3effectors.audit;
    const aS = DATA.allt3effectors.summary;

    document.getElementById("nav-count-t3epedia").textContent = fmt(tA.curated_papers_total);
    document.getElementById("nav-count-t3epreprints").textContent = fmt(pA.active_preprints_total + pA.published_archive_total);
    document.getElementById("nav-count-reft3effectors").textContent = fmt(rA.total_reference_effectors);
    document.getElementById("nav-count-allt3effectors").textContent = fmt(aS.effectors.t3ss_backed_protein_ids);

    document.getElementById("kpi-t3epedia").textContent = fmt(tA.curated_papers_total);
    const tSpan = tA.year_span && tA.year_span.length === 2 ? tA.year_span[0] + "–" + tA.year_span[1] : "1999–2026";
    document.getElementById("kpi-t3epedia-sub").textContent = fmt(tA.total_verified_claims) + " verified claims (" + tSpan + ") + " + fmt(tA.foundational_credit_index_total || 0) + " credited";

    document.getElementById("kpi-t3epreprints").textContent = fmt(pA.active_preprints_total);
    document.getElementById("kpi-t3epreprints-sub").textContent = "active (" + fmt(pA.published_archive_total) + " archived in journals)";

    document.getElementById("kpi-reft3effectors").textContent = fmt(rA.total_reference_effectors);
    document.getElementById("kpi-reft3effectors-sub").textContent = fmt(rA.unique_genera) + " genera, " + fmt(rA.with_uniprot_accession_and_sequence) + " UniProt seqs";

    document.getElementById("kpi-allt3effectors").textContent = fmt(aS.effectors.t3ss_backed_protein_ids);
    document.getElementById("kpi-allt3effectors-sub").textContent = "T3SS-backed across " + fmt(aS.genomes.total_assemblies_harvested) + " genomes";

    document.getElementById("footer-stamp").textContent =
      "Bundle generated " + DATA.generated_at_utc + ". Verify individual paper licenses before downstream reuse.";
  }

  function switchPillar(pillar, preserveHash) {
    state.pillar = pillar;
    for (const btn of document.querySelectorAll(".nav-tab")) {
      btn.setAttribute("aria-selected", btn.dataset.pillar === pillar ? "true" : "false");
    }
    if (!preserveHash && window.location.hash !== "#" + pillar) {
      history.replaceState(null, "", "#" + pillar);
    }
    render();
  }

  for (const btn of document.querySelectorAll(".nav-tab")) {
    btn.addEventListener("click", () => switchPillar(btn.dataset.pillar));
  }
  for (const cell of document.querySelectorAll("[data-pillar-jump]")) {
    cell.addEventListener("click", () => {
      switchPillar(cell.dataset.pillarJump);
      document.getElementById("pillar-root").scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }
  for (const link of document.querySelectorAll("[data-route-link]")) {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      switchPillar(link.dataset.routeLink);
      document.getElementById("pillar-root").scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }
  function applyHashRoute(rawHash) {
    const clean = (rawHash || "").replace(/^#/, "");
    if (!clean) return false;
    const parts = clean.split("/");
    const head = parts[0];
    if (head === "allt3effectors") {
      if (parts[1] === "family" && parts[2]) {
        state.all.view = "effectors";
        state.all.family = decodeURIComponent(parts.slice(2).join("/"));
        state.all.genus = "";
        state.all.cluster = "";
        state.all.page = 1;
      } else if (parts[1] === "genus" && parts[2]) {
        state.all.view = "effectors";
        state.all.genus = decodeURIComponent(parts.slice(2).join("/"));
        state.all.family = "";
        state.all.cluster = "";
        state.all.page = 1;
      } else if (parts[1] === "cluster" && parts[2]) {
        state.all.view = "effectors";
        state.all.cluster = decodeURIComponent(parts.slice(2).join("/"));
        state.all.family = "";
        state.all.genus = "";
        state.all.page = 1;
      } else if (parts[1] === "effectors") {
        state.all.view = "effectors";
        state.all.page = 1;
      }
      switchPillar("allt3effectors", parts.length > 1);
      return true;
    }
    if (head === "reft3effectors" && parts[1]) {
      const targetId = decodeURIComponent(parts.slice(1).join("/"));
      switchPillar("reft3effectors", true);
      const found = (DATA.reft3effectors.items || []).find((x) => x.ref_id === targetId);
      if (found) showRefDrawer(found);
      return true;
    }
    if (head === "similarity") {
      if (parts[1]) {
        const preId = decodeURIComponent(parts.slice(1).join("/"));
        switchPillar("similarity", true);
        prefillSimFromRefseq(preId);
        return true;
      }
      switchPillar("similarity");
      return true;
    }
    if (["t3epedia", "t3epreprints", "reft3effectors", "about", "citations", "team"].includes(head)) {
      switchPillar(head);
      return true;
    }
    return false;
  }

  window.addEventListener("hashchange", () => {
    applyHashRoute(window.location.hash);
  });
  document.getElementById("cta-browse-t3epedia").addEventListener("click", () => {
    switchPillar("t3epedia");
    document.getElementById("pillar-root").scrollIntoView({ behavior: "smooth", block: "start" });
  });
  document.getElementById("cta-browse-preprints").addEventListener("click", () => {
    state.pre.lifecycle = "active";
    switchPillar("t3epreprints");
    document.getElementById("pillar-root").scrollIntoView({ behavior: "smooth", block: "start" });
  });

  function renderDistBlock(title, countsMap, total, classMap) {
    const entries = Object.entries(countsMap).sort((a, b) => b[1] - a[1]);
    return el("div", { className: "chart-block" }, [
      el("div", { className: "chart-title", textContent: title }),
      el(
        "div",
        { className: "dist-list" },
        entries.map(([k, v]) => {
          const niceLabel = ROLE_LABEL[k] || CRIT_LABEL[k] || MODE_LABEL[k] || k;
          return el("div", { className: "dist-row" }, [
            el("span", { className: "dist-name", title: niceLabel, textContent: niceLabel }),
            el("div", { className: "dist-track" }, [
              el("div", {
                className: "dist-bar " + ((classMap && classMap[k]) || "general"),
                style: "width:" + Math.max(2, Math.round((v / Math.max(1, total)) * 100)) + "%",
              }),
            ]),
            el("span", { className: "dist-num", textContent: fmt(v) }),
          ]);
        })
      ),
    ]);
  }

  function renderYearChart(title, byYear) {
    const years = Object.keys(byYear).sort();
    const maxV = Math.max(1, ...years.map((y) => byYear[y]));
    return el("div", { className: "chart-block" }, [
      el("div", { className: "chart-title", textContent: title }),
      el(
        "div",
        { className: "bar-chart", role: "img", "aria-label": title },
        years.map((y) => {
          const val = byYear[y] || 0;
          const pct = Math.max(6, Math.round((val / maxV) * 68));
          return el("div", { className: "bar-col" }, [
            el("span", { className: "bar-val", textContent: fmt(val) }),
            el("div", { className: "bar-fill", style: "height:" + pct + "px", title: y + ": " + val }),
            el("span", { className: "bar-lbl", textContent: y }),
          ]);
        })
      ),
    ]);
  }

  /* ================= PILLAR 1: T3EPEDIA ================= */
  function showPaperDrawer(p) {
    const doiLink = p.doi
      ? el("a", { href: "https://doi.org/" + p.doi, target: "_blank", rel: "noopener noreferrer", textContent: p.doi })
      : "—";
    const pmcLink = p.pmcid
      ? el("a", { href: "https://europepmc.org/article/PMC/" + p.pmcid, target: "_blank", rel: "noopener noreferrer", textContent: p.pmcid })
      : "—";

    const dl = el("dl", { className: "meta-dl" }, [
      el("dt", { textContent: "Bacterial species" }),
      el("dd", { className: "cell-species", textContent: p.bacterial_species }),
      el("dt", { textContent: "Native hosts" }),
      el("dd", { textContent: (p.native_hosts || []).join(", ") || "—" }),
      el("dt", { textContent: "Assay systems" }),
      el("dd", { textContent: (p.assay_systems || []).join(", ") || "—" }),
      el("dt", { textContent: "Effectors" }),
      el("dd", { className: "mono", textContent: (p.effector_names || []).join(", ") || "—" }),
      el("dt", { textContent: "Publication" }),
      el("dd", { textContent: (p.journal ? p.journal + " (" + p.pub_date + ")" : p.pub_date) }),
      el("dt", { textContent: "Identifiers" }),
      el("dd", {}, [doiLink, p.pmcid ? " / " : "", p.pmcid ? pmcLink : "", p.pmid ? " / PMID " + p.pmid : ""]),
      el("dt", { textContent: "License & OA" }),
      el("dd", { textContent: (p.license || "check source") + (p.oa_status ? " (" + p.oa_status + ")" : "") }),
      p.data_accessions_or_code.length ? el("dt", { textContent: "Data / accessions" }) : null,
      p.data_accessions_or_code.length ? el("dd", { className: "mono", textContent: p.data_accessions_or_code.join(", ") }) : null,
    ]);

    const claimsWrap = el("div", {}, [
      el("div", { className: "section-heading", textContent: "Verified atomic experimental claims (" + p.claims_count + ")" }),
      ...p.claims.map((c) => {
        const prov = c.provenance || {};
        const boxStr = prov.fields && prov.fields.key_claim && prov.fields.key_claim.box
          ? ", box [" + prov.fields.key_claim.box.x + ", " + prov.fields.key_claim.box.y + "]"
          : "";
        return el("div", { className: "claim-item" }, [
          el("div", { className: "chip-row" }, [
            el("span", { className: "chip outline mono", textContent: c.claim_id }),
            ...((c.effector_names || []).slice(0, 4).map((ef) => el("span", { className: "chip", textContent: ef }))),
          ]),
          el("p", { className: "claim-text", textContent: c.key_claim }),
          c.quantitative_or_control_evidence
            ? el("p", { className: "claim-ev", textContent: "Evidence: " + c.quantitative_or_control_evidence })
            : null,
          prov.target_text
            ? el("div", { className: "quote-box" }, [
                el("div", { textContent: "“" + prov.target_text + "”" }),
                el("div", {
                  className: "quote-cite",
                  textContent: (prov.file_path || p.source_file_path) + (prov.page_number ? ", p. " + prov.page_number : "") + boxStr + (c.section_locator ? " (" + c.section_locator + ")" : ""),
                }),
              ])
            : null,
        ]);
      }),
    ]);

    openDrawer(
      p.title,
      [
        modeChip(p.interaction_mode),
        el("span", { className: "chip outline", textContent: ROLE_LABEL[p.contribution_role] || p.contribution_role || "Modern primary" }),
        el("span", { className: "chip outline tabular", textContent: p.pub_year }),
        el("span", { className: "chip badge-yes", textContent: "verified claims" }),
      ],
      [dl, claimsWrap]
    );
  }

  function renderT3Epedia() {
    const a = DATA.t3epedia.audit;
    const credit = DATA.t3epedia.credit_index || [];
    const tSpan = a.year_span && a.year_span.length === 2 ? a.year_span[0] + "–" + a.year_span[1] : "1999–2026";

    const header = el("div", { className: "panel-header" }, [
      el("div", {}, [
        el("h2", { textContent: "T3Epedia — peer-reviewed Versions of Record" }),
        el("p", { className: "panel-desc", textContent: "Contribution-based corpus (" + tSpan + ", no year quotas) uniting foundational effector first descriptions, NLR/ETI trails, enzymology, structures, symbiosis, and modern breakthroughs — plus " + fmt(credit.length) + " non-OA Swiss-Prot first-description references credited without ungrounded claims." }),
      ]),
      el("div", { className: "panel-meta", textContent: fmt(a.total_verified_claims) + " verified claims, 0 rejected, 0 missing boxes" }),
    ]);

    const subTabs = el("div", { className: "sub-tabs" }, [
      el("button", { className: "sub-tab", type: "button", "aria-pressed": state.t3e.view === "curated" ? "true" : "false", onclick: () => { state.t3e.view = "curated"; render(); }, textContent: "Curated VoRs (" + fmt(a.curated_papers_total) + ")" }),
      el("button", { className: "sub-tab", type: "button", "aria-pressed": state.t3e.view === "credit" ? "true" : "false", onclick: () => { state.t3e.view = "credit"; state.t3e.cpage = 1; render(); }, textContent: "Foundational index — non-OA credit (" + fmt(credit.length) + ")" }),
    ]);

    if (state.t3e.view === "credit") {
      const cqIn = el("input", { className: "input", id: "t3ec-search", type: "search", placeholder: "Search effector, title, authors, journal, or PMID/DOI…", value: state.t3e.cq });
      cqIn.addEventListener("input", (e) => { state.t3e.cq = e.target.value; state.t3e.cpage = 1; updateT3ECreditTable(); });

      const cModeCounts = {};
      credit.forEach((x) => { const m = x.interaction_mode || "multi_kingdom_or_general"; cModeCounts[m] = (cModeCounts[m] || 0) + 1; });
      const cmSel = el("select", { className: "select", id: "t3ec-mode" }, [
        el("option", { value: "", textContent: "All modes" }),
        ...Object.keys(cModeCounts).sort().map((m) => el("option", { value: m, textContent: (MODE_LABEL[m] || m) + " (" + cModeCounts[m] + ")", selected: state.t3e.cmode === m })),
      ]);
      cmSel.addEventListener("change", (e) => { state.t3e.cmode = e.target.value; state.t3e.cpage = 1; render(); });

      const eraSel = el("select", { className: "select", id: "t3ec-era" }, [
        el("option", { value: "", textContent: "All eras (1985–2023)" }),
        ...[["1985-1994", "1985–1994"], ["1995-1999", "1995–1999"], ["2000-2004", "2000–2004"], ["2005-2009", "2005–2009"], ["2010-2014", "2010–2014"], ["2015-2026", "2015–2026"]].map(([v, l]) => el("option", { value: v, textContent: l, selected: state.t3e.cera === v })),
      ]);
      eraSel.addEventListener("change", (e) => { state.t3e.cera = e.target.value; state.t3e.cpage = 1; render(); });

      const toolbar = el("div", { className: "toolbar" }, [
        el("div", { className: "field field-grow" }, [el("label", { for: "t3ec-search", textContent: "Search foundational credit index" }), cqIn]),
        el("div", { className: "field" }, [el("label", { for: "t3ec-mode", textContent: "Interaction mode" }), cmSel]),
        el("div", { className: "field" }, [el("label", { for: "t3ec-era", textContent: "Era" }), eraSel]),
      ]);

      root.replaceChildren(
        header,
        subTabs,
        el("p", { className: "cell-sub", style: "margin:0.85rem 0 0", textContent: "Paywalled or non-PMC first-description papers linked to reviewed Swiss-Prot RefT3Effectors entries. Listed strictly for scientific credit — zero abstract-only claims extracted (claims: [])." }),
        toolbar,
        el("div", { className: "result-bar", id: "t3ec-res-bar" }),
        el("div", { className: "table-wrap", id: "t3ec-table-wrap" }),
        el("div", { className: "pagination", id: "t3ec-pag" })
      );
      updateT3ECreditTable();
      return;
    }

    const charts = el("div", { className: "charts-row" }, [
      renderDistBlock("Contribution role (" + fmt(a.curated_papers_total) + " VoRs, " + tSpan + ")", a.by_contribution_role || {}, a.curated_papers_total, {}),
      renderDistBlock("Biological interaction mode", a.by_interaction_mode, a.curated_papers_total, MODE_CLASS),
    ]);

    const searchIn = el("input", {
      className: "input",
      id: "t3e-search",
      type: "search",
      placeholder: "Search effector, species, host, or title…",
      value: state.t3e.q,
    });
    searchIn.addEventListener("input", (e) => {
      state.t3e.q = e.target.value;
      updateT3ETable();
    });

    const roleCounts = a.by_contribution_role || {};
    const roleSel = el("select", { className: "select", id: "t3e-role" }, [
      el("option", { value: "", textContent: "All roles" }),
      ...Object.keys(roleCounts).sort().map((rl) => el("option", { value: rl, textContent: (ROLE_LABEL[rl] || rl) + " (" + roleCounts[rl] + ")", selected: state.t3e.role === rl })),
    ]);
    roleSel.addEventListener("change", (e) => { state.t3e.role = e.target.value; render(); });

    const yrSel = el("select", { className: "select", id: "t3e-year" }, [
      el("option", { value: "", textContent: "All years" }),
      ...Object.keys(a.by_year).sort().reverse().map((y) => el("option", { value: y, textContent: y + " (" + a.by_year[y] + ")", selected: state.t3e.year === y })),
    ]);
    yrSel.addEventListener("change", (e) => { state.t3e.year = e.target.value; render(); });

    const modeSel = el("select", { className: "select", id: "t3e-mode" }, [
      el("option", { value: "", textContent: "All modes" }),
      ...Object.keys(a.by_interaction_mode).sort().map((m) => el("option", { value: m, textContent: (MODE_LABEL[m] || m) + " (" + a.by_interaction_mode[m] + ")", selected: state.t3e.mode === m })),
    ]);
    modeSel.addEventListener("change", (e) => { state.t3e.mode = e.target.value; render(); });

    const sortSel = el("select", { className: "select", id: "t3e-sort" }, [
      el("option", { value: "year_desc", textContent: "Newest first", selected: state.t3e.sort === "year_desc" }),
      el("option", { value: "year_asc", textContent: "Oldest first", selected: state.t3e.sort === "year_asc" }),
      el("option", { value: "claims_desc", textContent: "Most claims", selected: state.t3e.sort === "claims_desc" }),
      el("option", { value: "cited_desc", textContent: "Most cited", selected: state.t3e.sort === "cited_desc" }),
    ]);
    sortSel.addEventListener("change", (e) => { state.t3e.sort = e.target.value; render(); });

    const toolbar = el("div", { className: "toolbar" }, [
      el("div", { className: "field field-grow" }, [el("label", { for: "t3e-search", textContent: "Search" }), searchIn]),
      el("div", { className: "field" }, [el("label", { for: "t3e-role", textContent: "Contribution" }), roleSel]),
      el("div", { className: "field" }, [el("label", { for: "t3e-mode", textContent: "Interaction mode" }), modeSel]),
      el("div", { className: "field" }, [el("label", { for: "t3e-year", textContent: "Year" }), yrSel]),
      el("div", { className: "field" }, [el("label", { for: "t3e-sort", textContent: "Sort" }), sortSel]),
    ]);

    const resBar = el("div", { className: "result-bar", id: "t3e-res-bar" });
    const wrap = el("div", { className: "table-wrap", id: "t3e-table-wrap" });

    root.replaceChildren(header, subTabs, charts, toolbar, resBar, wrap);
    updateT3ETable();
  }

  function updateT3ECreditTable() {
    const credit = DATA.t3epedia.credit_index || [];
    const q = state.t3e.cq.trim().toLowerCase();
    const era = state.t3e.cera;
    let [emin, emax] = [0, 9999];
    if (era) { const pts = era.split("-"); emin = Number(pts[0]); emax = Number(pts[1]); }

    const filtered = credit.filter((x) => {
      if (state.t3e.cmode && x.interaction_mode !== state.t3e.cmode) return false;
      if (era) { const y = Number(x.pub_year || 0); if (y < emin || y > emax) return false; }
      if (q) {
        const hay = [x.pmid, x.doi, x.title, x.authors, x.journal, ...(x.linked_effectors || [])].join(" ").toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    const rb = document.getElementById("t3ec-res-bar");
    const tw = document.getElementById("t3ec-table-wrap");
    const pg = document.getElementById("t3ec-pag");
    if (!rb || !tw || !pg) return;

    const totalPages = Math.max(1, Math.ceil(filtered.length / state.t3e.cpageSize));
    if (state.t3e.cpage > totalPages) state.t3e.cpage = totalPages;
    const start = (state.t3e.cpage - 1) * state.t3e.cpageSize;
    const pageRows = filtered.slice(start, start + state.t3e.cpageSize);
    rb.textContent = "Showing " + fmt(pageRows.length) + " of " + fmt(filtered.length) + " non-OA foundational references (page " + state.t3e.cpage + " of " + totalPages + ").";

    if (!pageRows.length) {
      tw.replaceChildren(el("div", { className: "empty-state", textContent: "No foundational references match the current filters." }));
      pg.replaceChildren();
      return;
    }

    const tbody = el("tbody", {}, pageRows.map((x) => el("tr", {}, [
      el("td", { className: "cell-num", textContent: x.pub_year || "—" }),
      el("td", {}, [
        el("div", { className: "cell-title", textContent: x.title }),
        el("div", { className: "cell-sub", textContent: (x.authors ? String(x.authors).slice(0, 90) + (String(x.authors).length > 90 ? "…" : "") : "") + (x.journal ? " — " + x.journal : "") }),
      ]),
      el("td", { className: "mono", textContent: (x.linked_effectors || []).slice(0, 5).join(", ") }),
      el("td", {}, modeChip(x.interaction_mode || "multi_kingdom_or_general")),
      el("td", { className: "cell-num", textContent: fmt(x.cited_by_count || 0) }),
      el("td", {}, el("div", { className: "chip-row" }, [
        x.doi ? el("a", { className: "chip outline chip-link", href: "https://doi.org/" + x.doi, target: "_blank", rel: "noopener noreferrer", textContent: "DOI" }) : null,
        x.pmid ? el("a", { className: "chip outline chip-link mono", href: "https://pubmed.ncbi.nlm.nih.gov/" + encodeURIComponent(x.pmid) + "/", target: "_blank", rel: "noopener noreferrer", textContent: "PMID " + x.pmid }) : null,
      ])),
    ])));

    tw.replaceChildren(el("table", {}, [
      el("thead", {}, el("tr", {}, ["Year", "Study", "Linked effectors", "Mode", "Citations", "Links"].map((h) => el("th", { textContent: h })))),
      tbody,
    ]));
    pg.replaceChildren(
      el("button", { className: "btn btn-sm", type: "button", disabled: state.t3e.cpage <= 1, textContent: "Previous", onclick: () => { state.t3e.cpage -= 1; updateT3ECreditTable(); } }),
      el("span", { textContent: state.t3e.cpage + " / " + totalPages }),
      el("button", { className: "btn btn-sm", type: "button", disabled: state.t3e.cpage >= totalPages, textContent: "Next", onclick: () => { state.t3e.cpage += 1; updateT3ECreditTable(); } })
    );
  }

  function updateT3ETable() {
    const papers = DATA.t3epedia.papers;
    const q = state.t3e.q.trim().toLowerCase();
    const filtered = papers.filter((p) => {
      if (state.t3e.year && String(p.pub_year) !== state.t3e.year) return false;
      if (state.t3e.mode && p.interaction_mode !== state.t3e.mode) return false;
      if (state.t3e.role && (p.contribution_role || "modern_primary_research") !== state.t3e.role) return false;
      if (q) {
        const hay = [
          p.paper_id, p.title, p.bacterial_species, p.journal, p.contribution_role,
          ...(p.effector_names || []), ...(p.native_hosts || []),
          ...(p.host_targets_or_substrates || []),
        ].join(" ").toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
    filtered.sort((x, y) => {
      if (state.t3e.sort === "year_asc") return (x.pub_year - y.pub_year) || x.paper_id.localeCompare(y.paper_id);
      if (state.t3e.sort === "claims_desc") return (y.claims_count - x.claims_count) || (y.pub_year - x.pub_year);
      if (state.t3e.sort === "cited_desc") return ((y.cited_by_count || 0) - (x.cited_by_count || 0)) || (y.pub_year - x.pub_year);
      return (y.pub_year - x.pub_year) || x.paper_id.localeCompare(y.paper_id);
    });

    const rb = document.getElementById("t3e-res-bar");
    const tw = document.getElementById("t3e-table-wrap");
    if (!rb || !tw) return;
    rb.textContent = "Showing " + fmt(filtered.length) + " of " + fmt(papers.length) + " VoRs (" + fmt(filtered.reduce((s, p) => s + p.claims_count, 0)) + " claims). Select any row to inspect verbatim quotes.";

    if (!filtered.length) {
      tw.replaceChildren(el("div", { className: "empty-state", textContent: "No T3Epedia VoRs match the current filters." }));
      return;
    }

    const tbody = el(
      "tbody",
      {},
      filtered.map((p) =>
        el(
          "tr",
          {
            className: "row-clickable",
            tabindex: "0",
            onclick: () => showPaperDrawer(p),
            onkeydown: (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); showPaperDrawer(p); } },
          },
          [
            el("td", { className: "cell-num", textContent: p.pub_year }),
            el("td", {}, [
              el("div", { className: "cell-title", textContent: p.title }),
              el("div", { className: "cell-sub", textContent: p.paper_id + (p.journal ? ", " + p.journal : "") + " (" + (ROLE_LABEL[p.contribution_role] || p.contribution_role || "Modern primary") + ")" }),
            ]),
            el("td", {}, [
              el("div", { className: "cell-species", textContent: p.bacterial_species }),
              el("div", { className: "cell-sub", textContent: (p.effector_names || []).slice(0, 5).join(", ") }),
            ]),
            el("td", {}, modeChip(p.interaction_mode)),
            el("td", { className: "cell-num", textContent: p.claims_count }),
          ]
        )
      )
    );

    tw.replaceChildren(
      el("table", {}, [
        el("thead", {}, el("tr", {}, [
          el("th", { textContent: "Year" }),
          el("th", { textContent: "Study" }),
          el("th", { textContent: "Species and effectors" }),
          el("th", { textContent: "Mode" }),
          el("th", { textContent: "Claims" }),
        ])),
        tbody,
      ])
    );
  }

  /* ================= PILLAR 2: T3EPREPRINTS ================= */
  function showPreprintDrawer(p) {
    const g = p.graduation || {};
    const doiLink = p.doi
      ? el("a", { href: "https://doi.org/" + p.doi, target: "_blank", rel: "noopener noreferrer", textContent: p.doi })
      : "—";

    const badges = p.badges || {};
    const badgeNodes = [
      el("span", { className: "chip " + (badges.native_host_tested ? "badge-yes" : "outline"), textContent: badges.native_host_tested ? "Native host tested" : "Heterologous / in vitro" }),
      badges.structural_data ? el("span", { className: "chip badge-yes", textContent: "Structural data" }) : null,
      badges.open_data_or_code ? el("span", { className: "chip badge-yes", textContent: "Open data / code" }) : null,
    ].filter(Boolean);

    const pqi = p.preprint_qualitative_inputs || {};
    const dl = el("dl", { className: "meta-dl" }, [
      el("dt", { textContent: "Lifecycle" }),
      el("dd", { textContent: g.graduated ? "Published-in-journal archive" : "Active preprint" }),
      g.graduated ? el("dt", { textContent: "Published VoR" }) : null,
      g.graduated
        ? el("dd", {}, [
            el("a", { href: "https://doi.org/" + g.published_doi, target: "_blank", rel: "noopener noreferrer", textContent: g.published_doi }),
            g.published_date ? " (" + g.published_date + ")" : "",
          ])
        : null,
      el("dt", { textContent: "Posted v1" }),
      el("dd", { className: "tabular", textContent: p.v1_date + " (" + p.server + ")" }),
      el("dt", { textContent: "Bacterial species" }),
      el("dd", { className: "cell-species", textContent: p.bacterial_species }),
      el("dt", { textContent: "Native hosts" }),
      el("dd", { textContent: (p.native_hosts || []).join(", ") || "—" }),
      el("dt", { textContent: "Assay systems" }),
      el("dd", { textContent: (p.assay_systems || []).join(", ") || "—" }),
      el("dt", { textContent: "Rank rule" }),
      el("dd", { className: "mono", textContent: p.rank_rule_id }),
      el("dt", { textContent: "Quality tier" }),
      el("dd", { textContent: p.quality_tier }),
      el("dt", { textContent: "Qualitative axes" }),
      el("dd", { className: "mono", textContent: "rigor=" + (pqi.evidence_rigor || "—") + ", novelty=" + (pqi.novelty_vs_t3epedia || "—") + ", scope=" + (pqi.utility_scope || "—") }),
      el("dt", { textContent: "Preprint DOI" }),
      el("dd", {}, doiLink),
      badges.data_and_resources_note ? el("dt", { textContent: "Data & resources" }) : null,
      badges.data_and_resources_note ? el("dd", { textContent: badges.data_and_resources_note }) : null,
    ]);

    const reviewBlock = el("div", {}, [
      el("div", { className: "section-heading", textContent: "Non-punitive objective review" }),
      el("p", { className: "claim-text", textContent: p.experimental_outputs_summary }),
      p.strengths.length
        ? el("div", { style: "margin-top:0.85rem" }, [
            el("div", { className: "section-heading", textContent: "Strengths accomplished" }),
            el("ul", { className: "strength-list" }, p.strengths.map((s) => el("li", { textContent: s }))),
          ])
        : null,
      p.scope_and_context
        ? el("div", { className: "quote-box", style: "margin-top:0.85rem" }, [
            el("div", { textContent: p.scope_and_context }),
          ])
        : null,
      el("div", { className: "chip-row", style: "margin-top:0.85rem" }, badgeNodes),
    ]);

    const claimsBlock = el("div", {}, [
      el("div", { className: "section-heading", textContent: "Verified atomic claims (" + p.claims_count + ")" }),
      ...p.claims.map((c) => {
        const prov = c.provenance || {};
        return el("div", { className: "claim-item" }, [
          el("div", { className: "chip-row" }, [
            el("span", { className: "chip outline mono", textContent: c.claim_id }),
            tierChip(c.rank_tier),
            el("span", { className: "chip outline mono", textContent: c.rank_rule_id }),
          ]),
          el("p", { className: "claim-text", textContent: c.key_claim }),
          c.quantitative_or_control_evidence
            ? el("p", { className: "claim-ev", textContent: "Evidence: " + c.quantitative_or_control_evidence })
            : null,
          prov.target_text
            ? el("div", { className: "quote-box" }, [
                el("div", { textContent: "“" + prov.target_text + "”" }),
                el("div", {
                  className: "quote-cite",
                  textContent: (prov.file_path || p.source_file_path) + (prov.page_number ? ", p. " + prov.page_number : ""),
                }),
              ])
            : null,
        ]);
      }),
    ]);

    openDrawer(
      p.title,
      [tierChip(p.rank_tier), modeChip(p.interaction_mode), el("span", { className: "chip outline", textContent: p.quality_tier })],
      [dl, reviewBlock, claimsBlock]
    );
  }

  function renderT3Epreprints() {
    const a = DATA.t3epreprints.audit;
    const act = DATA.t3epreprints.active;
    const arch = DATA.t3epreprints.archive;

    const header = el("div", { className: "panel-header" }, [
      el("div", {}, [
        el("h2", { textContent: "T3Epreprints — living preprint tracker" }),
        el("p", { className: "panel-desc", textContent: "Non-punitive, zero-numeric reviews using transparent R1–R7 rules relative to T3Epedia. Active preprints are strictly separated from preprints that have graduated into peer-reviewed journals." }),
      ]),
      el("div", { className: "panel-meta", textContent: "0 punitive hits, 0 prestige terms, 0 numeric scores" }),
    ]);

    const seg = el("div", { className: "segmented", role: "group", "aria-label": "Lifecycle partition" }, [
      el("button", {
        className: "seg-btn",
        type: "button",
        "aria-pressed": state.pre.lifecycle === "active" ? "true" : "false",
        onclick: () => { state.pre.lifecycle = "active"; render(); },
      }, ["Active preprints", el("span", { className: "nav-count", textContent: fmt(act.length) })]),
      el("button", {
        className: "seg-btn",
        type: "button",
        "aria-pressed": state.pre.lifecycle === "archive" ? "true" : "false",
        onclick: () => { state.pre.lifecycle = "archive"; render(); },
      }, ["Published-in-journal archive", el("span", { className: "nav-count", textContent: fmt(arch.length) })]),
    ]);

    const charts = el("div", { className: "charts-row" }, [
      renderDistBlock("Active preprints by interaction mode", a.active_by_interaction_mode, act.length, MODE_CLASS),
      renderDistBlock("Active preprints by quality tier", a.active_by_quality_tier, act.length, {}),
    ]);

    const searchIn = el("input", {
      className: "input",
      id: "pre-search",
      type: "search",
      placeholder: "Search effector, species, server, or title…",
      value: state.pre.q,
    });
    searchIn.addEventListener("input", (e) => { state.pre.q = e.target.value; updatePreprintTable(); });

    const rankSel = el("select", { className: "select", id: "pre-rank" }, [
      el("option", { value: "", textContent: "All rank tiers" }),
      ...["Breakthrough", "Major advance", "Notable advance"].map((t) => el("option", { value: t, textContent: t, selected: state.pre.rank === t })),
    ]);
    rankSel.addEventListener("change", (e) => { state.pre.rank = e.target.value; render(); });

    const modeSel = el("select", { className: "select", id: "pre-mode" }, [
      el("option", { value: "", textContent: "All modes" }),
      ...Object.keys(MODE_LABEL).map((m) => el("option", { value: m, textContent: MODE_LABEL[m], selected: state.pre.mode === m })),
    ]);
    modeSel.addEventListener("change", (e) => { state.pre.mode = e.target.value; render(); });

    const toolbar = el("div", { className: "toolbar" }, [
      el("div", { className: "field" }, [el("label", { textContent: "Partition" }), seg]),
      el("div", { className: "field field-grow" }, [el("label", { for: "pre-search", textContent: "Search" }), searchIn]),
      el("div", { className: "field" }, [el("label", { for: "pre-rank", textContent: "Rank tier" }), rankSel]),
      el("div", { className: "field" }, [el("label", { for: "pre-mode", textContent: "Mode" }), modeSel]),
    ]);

    const resBar = el("div", { className: "result-bar", id: "pre-res-bar" });
    const wrap = el("div", { className: "table-wrap", id: "pre-table-wrap" });
    root.replaceChildren(header, charts, toolbar, resBar, wrap);
    updatePreprintTable();
  }

  function updatePreprintTable() {
    const src = state.pre.lifecycle === "archive" ? DATA.t3epreprints.archive : DATA.t3epreprints.active;
    const q = state.pre.q.trim().toLowerCase();
    const filtered = src.filter((p) => {
      if (state.pre.rank && p.rank_tier !== state.pre.rank) return false;
      if (state.pre.mode && p.interaction_mode !== state.pre.mode) return false;
      if (q) {
        const hay = [p.title, p.bacterial_species, p.server, p.doi, p.rank_rule_id, ...(p.effector_names || [])].join(" ").toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    const rb = document.getElementById("pre-res-bar");
    const tw = document.getElementById("pre-table-wrap");
    if (!rb || !tw) return;
    rb.textContent =
      "Showing " + fmt(filtered.length) + " of " + fmt(src.length) +
      (state.pre.lifecycle === "archive" ? " graduated journal records." : " active preprints.") +
      " Select any row to read the objective review and verified claims.";

    if (!filtered.length) {
      tw.replaceChildren(el("div", { className: "empty-state", textContent: "No preprints match the current filters." }));
      return;
    }

    const isArch = state.pre.lifecycle === "archive";
    const tbody = el(
      "tbody",
      {},
      filtered.map((p) => {
        const badges = p.badges || {};
        const bChips = [
          badges.native_host_tested ? el("span", { className: "chip badge-yes", textContent: "Native host" }) : null,
          badges.structural_data ? el("span", { className: "chip badge-yes", textContent: "Structure" }) : null,
          badges.open_data_or_code ? el("span", { className: "chip badge-yes", textContent: "Open data" }) : null,
        ].filter(Boolean);
        return el(
          "tr",
          {
            className: "row-clickable",
            tabindex: "0",
            onclick: () => showPreprintDrawer(p),
            onkeydown: (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); showPreprintDrawer(p); } },
          },
          [
            el("td", { className: "cell-num", textContent: p.v1_date }),
            el("td", {}, [
              el("div", { className: "cell-title", textContent: p.title }),
              el("div", { className: "cell-sub" }, [
                p.server + (p.effector_names.length ? ", " + p.effector_names.slice(0, 4).join(", ") : ""),
                isArch && p.graduation && p.graduation.published_doi
                  ? " (graduated: " + p.graduation.published_doi + ")"
                  : "",
              ]),
            ]),
            el("td", {}, [
              el("div", { className: "chip-row" }, [tierChip(p.rank_tier)]),
              el("div", { className: "cell-sub", textContent: p.quality_tier }),
            ]),
            el("td", {}, [
              el("div", { className: "chip-row" }, [modeChip(p.interaction_mode), ...bChips]),
            ]),
            el("td", { className: "cell-num", textContent: p.claims_count }),
          ]
        );
      })
    );

    tw.replaceChildren(
      el("table", {}, [
        el("thead", {}, el("tr", {}, [
          el("th", { textContent: "Posted v1" }),
          el("th", { textContent: isArch ? "Graduated preprint" : "Preprint" }),
          el("th", { textContent: "Rank and tier" }),
          el("th", { textContent: "Mode and badges" }),
          el("th", { textContent: "Claims" }),
        ])),
        tbody,
      ])
    );
  }

  /* ================= PILLAR 3: REFT3EFFECTORS ================= */
  function showRefDrawer(r) {
    const t3Links = (r.t3epedia_paper_ids || []).map((pid) =>
      el("button", {
        className: "link-btn",
        type: "button",
        textContent: pid,
        onclick: () => {
          const found = DATA.t3epedia.papers.find((x) => x.paper_id === pid);
          if (found) { switchPillar("t3epedia"); showPaperDrawer(found); }
        },
      })
    );
    const prLinks = (r.t3epreprint_ids || []).map((prid) =>
      el("button", {
        className: "link-btn",
        type: "button",
        textContent: prid.slice(0, 28) + (prid.length > 28 ? "…" : ""),
        title: prid,
        onclick: () => {
          const foundAct = DATA.t3epreprints.active.find((x) => x.preprint_id === prid);
          const foundArch = DATA.t3epreprints.archive.find((x) => x.preprint_id === prid);
          if (foundAct) { state.pre.lifecycle = "active"; switchPillar("t3epreprints"); showPreprintDrawer(foundAct); }
          else if (foundArch) { state.pre.lifecycle = "archive"; switchPillar("t3epreprints"); showPreprintDrawer(foundArch); }
        },
      })
    );

    const pg = r.pangenome_link;
    const dl = el("dl", { className: "meta-dl" }, [
      el("dt", { textContent: "Reference ID" }),
      el("dd", { className: "mono", textContent: r.ref_id }),
      el("dt", { textContent: "Bacterial species" }),
      el("dd", { className: "cell-species", textContent: r.bacterial_species }),
      r.uniprot_id ? el("dt", { textContent: "UniProtKB" }) : null,
      r.uniprot_id ? el("dd", {}, el("a", { href: "https://www.uniprot.org/uniprotkb/" + r.uniprot_id, target: "_blank", rel: "noopener noreferrer", textContent: r.uniprot_id })) : null,
      r.pdb_ids.length ? el("dt", { textContent: "PDB structures" }) : null,
      r.pdb_ids.length ? el("dd", { className: "mono", textContent: r.pdb_ids.join(", ") }) : null,
      r.pfam_ids.length ? el("dt", { textContent: "Pfam domains" }) : null,
      r.pfam_ids.length ? el("dd", { className: "mono", textContent: r.pfam_ids.join(", ") }) : null,
      r.ec_numbers.length ? el("dt", { textContent: "EC numbers" }) : null,
      r.ec_numbers.length ? el("dd", { className: "mono", textContent: r.ec_numbers.join(", ") }) : null,
      r.pmids.length ? el("dt", { textContent: "PubMed PMIDs" }) : null,
      r.pmids.length ? el("dd", { className: "mono", textContent: r.pmids.slice(0, 12).join(", ") }) : null,
      pg ? el("dt", { textContent: "AllT3Effectors link" }) : null,
      pg ? el("dd", {}, [
        el("a", { className: "mono effector-link", href: "effector.html?id=" + encodeURIComponent(pg.refseq_id), textContent: pg.refseq_id }),
        ", " + fmt(pg.assembly_count) + " assemblies, cluster ",
        el("button", { className: "link-btn mono", type: "button", onclick: () => { closeDrawer(); switchPillar("allt3effectors", true); jumpToAllEffectors({ cluster: pg.mmseqs_cluster_rep }); }, textContent: pg.mmseqs_cluster_rep }),
        " (n=" + fmt(pg.mmseqs_cluster_size) + ")",
      ]) : null,
    ]);

    const bodyNodes = [
      dl,
      el("div", {}, [
        el("div", { className: "section-heading", textContent: "Experimental validation criteria (" + r.validation_criteria.length + "/7)" }),
        el("div", { className: "chip-row" }, r.validation_criteria.map((c) => el("span", { className: "chip badge-yes", textContent: CRIT_LABEL[c] || c }))),
      ]),
      r.function_summary ? el("div", {}, [
        el("div", { className: "section-heading", textContent: "Function summary" }),
        el("p", { className: "claim-text", textContent: r.function_summary }),
      ]) : null,
      t3Links.length ? el("div", {}, [
        el("div", { className: "section-heading", textContent: "Linked T3Epedia VoRs" }),
        el("div", { className: "chip-row" }, t3Links),
      ]) : null,
      prLinks.length ? el("div", {}, [
        el("div", { className: "section-heading", textContent: "Linked T3Epreprints" }),
        el("div", { className: "chip-row" }, prLinks),
      ]) : null,
    ].filter(Boolean);

    if (r.aa_sequence) {
      const wrapped = r.aa_sequence.match(/.{1,60}/g).join("\n");
      const fasta = ">" + r.ref_id + " " + r.effector_name + "|" + r.interaction_mode + "\n" + wrapped;
      const copyBtn = el("button", {
        className: "btn btn-sm",
        type: "button",
        textContent: "Copy FASTA",
        onclick: async () => {
          try { await navigator.clipboard.writeText(fasta); copyBtn.textContent = "Copied"; setTimeout(() => { copyBtn.textContent = "Copy FASTA"; }, 1400); }
          catch (_) { copyBtn.textContent = "Select text below"; }
        },
      });
      const simBtn = el("button", {
        className: "btn btn-primary btn-sm",
        type: "button",
        textContent: "Find similar",
        onclick: () => {
          closeDrawer();
          state.sim.query = fasta;
          switchPillar("similarity");
          executeSimilaritySearch();
        },
      });
      bodyNodes.push(
        el("div", {}, [
          el("div", { style: "display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;gap:0.5rem;flex-wrap:wrap" }, [
            el("span", { className: "section-heading", style: "margin:0", textContent: "Protein sequence (" + r.seq_len + " aa)" }),
            el("div", { className: "panel-actions" }, [simBtn, copyBtn]),
          ]),
          el("pre", { className: "seq-box", textContent: fasta }),
        ])
      );
    }

    openDrawer(
      r.effector_name + (r.protein_full_name && r.protein_full_name !== r.effector_name ? " — " + r.protein_full_name : ""),
      [modeChip(r.interaction_mode), ...(r.sources || []).map((s) => el("span", { className: "chip outline", textContent: s.replaceAll("_", " ") }))],
      bodyNodes
    );
  }

  function renderRefT3() {
    const a = DATA.reft3effectors.audit;
    const header = el("div", { className: "panel-header" }, [
      el("div", {}, [
        el("h2", { textContent: "RefT3Effectors — experimentally validated reference set" }),
        el("p", { className: "panel-desc", textContent: "Canonical bacterial T3SS effectors anchored independently in UniProtKB/Swiss-Prot reviewed records and verified T3Epedia VoRs, cross-linked to T3Epreprints and the RefSeq pangenome." }),
      ]),
      el("div", { className: "panel-meta", textContent: fmt(a.linked_to_t3epedia_vors) + " T3Epedia, " + fmt(a.linked_to_t3epreprints) + " preprint, " + fmt(a.linked_to_allt3effectors_pangenome) + " pangenome links" }),
    ]);

    const charts = el("div", { className: "charts-row" }, [
      renderDistBlock("Reference effectors by validation criterion", a.by_validation_criterion, a.total_reference_effectors, {}),
      renderDistBlock("Reference effectors by interaction mode", a.by_interaction_mode, a.total_reference_effectors, MODE_CLASS),
    ]);

    const searchIn = el("input", { className: "input", id: "ref-search", type: "search", placeholder: "Search effector, UniProt, species, or PDB…", value: state.ref.q });
    searchIn.addEventListener("input", (e) => { state.ref.q = e.target.value; updateRefTable(); });

    const modeSel = el("select", { className: "select", id: "ref-mode" }, [
      el("option", { value: "", textContent: "All modes" }),
      ...Object.keys(a.by_interaction_mode).sort().map((m) => el("option", { value: m, textContent: (MODE_LABEL[m] || m) + " (" + a.by_interaction_mode[m] + ")", selected: state.ref.mode === m })),
    ]);
    modeSel.addEventListener("change", (e) => { state.ref.mode = e.target.value; render(); });

    const critSel = el("select", { className: "select", id: "ref-crit" }, [
      el("option", { value: "", textContent: "Any criterion" }),
      ...Object.keys(a.by_validation_criterion).sort().map((c) => el("option", { value: c, textContent: CRIT_LABEL[c] || c, selected: state.ref.criterion === c })),
    ]);
    critSel.addEventListener("change", (e) => { state.ref.criterion = e.target.value; render(); });

    const srcSel = el("select", { className: "select", id: "ref-src" }, [
      el("option", { value: "", textContent: "All sources" }),
      el("option", { value: "uniprot_swissprot_reviewed", textContent: "Has UniProt Swiss-Prot", selected: state.ref.source === "uniprot_swissprot_reviewed" }),
      el("option", { value: "t3epedia_verified_vor", textContent: "Has T3Epedia VoR", selected: state.ref.source === "t3epedia_verified_vor" }),
      el("option", { value: "both", textContent: "Both sources", selected: state.ref.source === "both" }),
    ]);
    srcSel.addEventListener("change", (e) => { state.ref.source = e.target.value; render(); });

    const toolbar = el("div", { className: "toolbar" }, [
      el("div", { className: "field field-grow" }, [el("label", { for: "ref-search", textContent: "Search" }), searchIn]),
      el("div", { className: "field" }, [el("label", { for: "ref-mode", textContent: "Interaction mode" }), modeSel]),
      el("div", { className: "field" }, [el("label", { for: "ref-crit", textContent: "Criterion" }), critSel]),
      el("div", { className: "field" }, [el("label", { for: "ref-src", textContent: "Source" }), srcSel]),
    ]);

    root.replaceChildren(
      header,
      charts,
      toolbar,
      el("div", { className: "result-bar", id: "ref-res-bar" }),
      el("div", { className: "table-wrap", id: "ref-table-wrap" })
    );
    updateRefTable();
  }

  function updateRefTable() {
    const items = DATA.reft3effectors.items;
    const q = state.ref.q.trim().toLowerCase();
    const filtered = items.filter((r) => {
      if (state.ref.mode && r.interaction_mode !== state.ref.mode) return false;
      if (state.ref.criterion && !(r.validation_criteria || []).includes(state.ref.criterion)) return false;
      if (state.ref.source === "both" && r.sources.length < 2) return false;
      if (state.ref.source && state.ref.source !== "both" && !r.sources.includes(state.ref.source)) return false;
      if (q) {
        const hay = [r.ref_id, r.effector_name, r.protein_full_name, r.uniprot_id, r.bacterial_species, ...(r.pdb_ids || [])].join(" ").toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    const rb = document.getElementById("ref-res-bar");
    const tw = document.getElementById("ref-table-wrap");
    if (!rb || !tw) return;
    rb.textContent = "Showing " + fmt(filtered.length) + " of " + fmt(items.length) + " reference effectors. Select any row for criteria, cross-links, and FASTA sequence.";

    if (!filtered.length) {
      tw.replaceChildren(el("div", { className: "empty-state", textContent: "No reference effectors match the current filters." }));
      return;
    }

    const tbody = el(
      "tbody",
      {},
      filtered.slice(0, 250).map((r) =>
        el(
          "tr",
          {
            className: "row-clickable",
            tabindex: "0",
            onclick: () => showRefDrawer(r),
            onkeydown: (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); showRefDrawer(r); } },
          },
          [
            el("td", {}, [
              el("div", { className: "cell-title", textContent: r.effector_name }),
              el("div", { className: "cell-sub mono", textContent: r.uniprot_id || r.ref_id }),
            ]),
            el("td", {}, [
              el("div", { className: "cell-species", textContent: r.bacterial_species }),
              r.seq_len ? el("div", { className: "cell-sub tabular", textContent: r.seq_len + " aa" + (r.pdb_ids.length ? ", " + r.pdb_ids.length + " PDB" : "") }) : null,
            ]),
            el("td", {}, modeChip(r.interaction_mode)),
            el("td", { className: "cell-num", textContent: r.validation_criteria.length + "/7" }),
            el("td", {}, el("div", { className: "chip-row" }, [
              r.t3epedia_paper_ids.length ? el("span", { className: "chip outline", textContent: "T3Epedia: " + r.t3epedia_paper_ids.length }) : null,
              r.t3epreprint_ids.length ? el("span", { className: "chip outline", textContent: "Preprints: " + r.t3epreprint_ids.length }) : null,
              r.pangenome_link ? el("span", { className: "chip badge-yes", textContent: fmt(r.pangenome_link.assembly_count) + " asm" }) : null,
            ])),
          ]
        )
      )
    );

    const extraNote = filtered.length > 250 ? el("div", { className: "cell-sub", style: "padding:0.75rem 0", textContent: "Displaying first 250 matches — refine search to narrow further." }) : null;
    tw.replaceChildren(
      el("table", {}, [
        el("thead", {}, el("tr", {}, [
          el("th", { textContent: "Effector" }),
          el("th", { textContent: "Species" }),
          el("th", { textContent: "Mode" }),
          el("th", { textContent: "Criteria" }),
          el("th", { textContent: "Cross-links" }),
        ])),
        tbody,
      ]),
      extraNote || ""
    );
  }

  /* ================= PILLAR 4: ALLT3EFFECTORS ================= */
  function ensureAllIndex(onDone) {
    if (window.OT3E_ALL_INDEX) {
      onDone();
      return;
    }
    allIndexCallbacks.push(onDone);
    if (allIndexLoading) return;
    allIndexLoading = true;
    allIndexError = "";
    const sc = document.createElement("script");
    sc.src = "data/allt3_index.js";
    const finish = (err) => {
      allIndexLoading = false;
      if (err) allIndexError = err;
      const cbs = allIndexCallbacks.slice();
      allIndexCallbacks = [];
      cbs.forEach((fn) => fn());
    };
    sc.onload = () => finish("");
    sc.onerror = () => finish("Could not load data/allt3_index.js.");
    document.head.appendChild(sc);
  }

  function loadShardScript(shardHex, cb) {
    window.OT3E_SHARDS = window.OT3E_SHARDS || {};
    if (window.OT3E_SHARDS[shardHex]) { cb(true); return; }
    const sc = document.createElement("script");
    sc.src = "data/effectors/s_" + shardHex + ".js";
    sc.onload = () => cb(true);
    sc.onerror = () => cb(false);
    document.head.appendChild(sc);
  }

  function scanClusterAlleles(clusterRep, queryStr, containerEl, btnEl) {
    if (!window.OT3E_SIM || !window.OT3E_SIM.alignPair) return;
    btnEl.disabled = true;
    containerEl.hidden = false;
    containerEl.replaceChildren(el("div", { className: "cluster-alleles-note", textContent: "Loading effector index for cluster " + clusterRep + "…" }));

    ensureAllIndex(() => {
      if (allIndexError || !window.OT3E_ALL_INDEX) {
        btnEl.disabled = false;
        containerEl.replaceChildren(el("div", { className: "cluster-alleles-note", textContent: allIndexError || "Could not load effector index." }));
        return;
      }
      const idx = window.OT3E_ALL_INDEX;
      const fams = idx.families, sps = idx.species, descs = idx.descriptions || [];
      const members = idx.rows.filter((r) => r[8] === clusterRep);
      if (!members.length) {
        btnEl.disabled = false;
        containerEl.replaceChildren(el("div", { className: "cluster-alleles-note", textContent: "No T3SS-backed alleles found for cluster " + clusterRep + "." }));
        return;
      }
      const shardSet = Array.from(new Set(members.map((r) => r[14])));
      let loaded = 0;
      let nextSh = 0;
      let active = 0;

      const startAlign = () => {
        const results = [];
        let mi = 0;
        const alignSlice = () => {
          const t0 = performance.now();
          while (mi < members.length && (performance.now() - t0) < 22) {
            const m = members[mi++];
            const bucket = window.OT3E_SHARDS && window.OT3E_SHARDS[m[14]];
            const rec = bucket && bucket[m[0]];
            if (!rec || !rec.seq) continue;
            const aln = window.OT3E_SIM.alignPair(queryStr, rec.seq);
            if (aln) {
              results.push({
                rid: m[0],
                name: m[1],
                family: fams[m[2]],
                species: sps[m[5]],
                desc: descs[m[15]] || "",
                len: m[6],
                asm: m[7],
                aln,
              });
            }
          }
          if (mi < members.length) {
            containerEl.replaceChildren(el("div", { className: "cluster-alleles-note", textContent: "Aligning alleles " + mi + " / " + members.length + " in cluster " + clusterRep + "…" }));
            setTimeout(alignSlice, 0);
            return;
          }
          results.sort((a, b) => (b.aln.identity - a.aln.identity) || (b.aln.rawScore - a.aln.rawScore));
          const top = results.slice(0, 25);
          const rowsEl = el("tbody", {}, top.map((it, k) => {
            const href = "effector.html?id=" + encodeURIComponent(it.rid);
            return el("tr", {}, [
              el("td", { className: "cell-num", textContent: k + 1 }),
              el("td", {}, [
                el("div", { className: "cell-title" }, el("a", { className: "effector-link mono", href, textContent: it.rid })),
                el("div", { className: "cell-sub", textContent: it.name + (it.desc && it.desc.toLowerCase() !== it.name.toLowerCase() ? " — " + it.desc : "") }),
              ]),
              el("td", { className: "cell-species", textContent: it.species }),
              el("td", { className: "cell-num", textContent: fmt(it.len) }),
              el("td", { className: "cell-num", textContent: it.aln.identity.toFixed(2) + "%" }),
              el("td", { className: "cell-num", textContent: it.aln.bits.toFixed(1) }),
              el("td", { className: "cell-num", textContent: it.aln.qCov.toFixed(0) + "%" }),
              el("td", { className: "cell-num", textContent: fmt(it.asm) }),
            ]);
          }));
          containerEl.replaceChildren(
            el("div", { className: "cluster-alleles-note", textContent: "Aligned " + fmt(results.length) + " T3SS-backed alleles in 90% cluster " + clusterRep + " (showing top " + top.length + " ranked by % identity):" }),
            el("div", { className: "table-wrap" }, el("table", {}, [
              el("thead", {}, el("tr", {}, ["#", "Allele / RefSeq", "Species", "Len", "Identity", "Bits", "Q-cov", "Asm"].map((h) => el("th", { textContent: h })))),
              rowsEl,
            ]))
          );
          btnEl.disabled = false;
          btnEl.textContent = "Rescan " + fmt(members.length) + " alleles";
        };
        containerEl.replaceChildren(el("div", { className: "cluster-alleles-note", textContent: "Aligning alleles 0 / " + members.length + " in cluster " + clusterRep + "…" }));
        setTimeout(alignSlice, 0);
      };

      const pumpShards = () => {
        if (loaded === shardSet.length) { startAlign(); return; }
        while (active < 6 && nextSh < shardSet.length) {
          const sh = shardSet[nextSh++];
          active++;
          loadShardScript(sh, () => {
            active--;
            loaded++;
            containerEl.replaceChildren(el("div", { className: "cluster-alleles-note", textContent: "Loading sequence shards " + loaded + " / " + shardSet.length + " for " + fmt(members.length) + " alleles…" }));
            pumpShards();
          });
        }
      };
      pumpShards();
    });
  }

  function scanSameLengthAlleles(queryStr, qLen, topFamilies, containerEl, btnEl) {
    if (!window.OT3E_SIM || !window.OT3E_SIM.alignPair) return;
    btnEl.disabled = true;
    containerEl.hidden = false;
    containerEl.replaceChildren(el("div", { className: "cluster-alleles-note", textContent: "Loading 55,435 effector index to check alleles with length " + (qLen - 2) + "–" + (qLen + 2) + " aa…" }));

    ensureAllIndex(() => {
      if (allIndexError || !window.OT3E_ALL_INDEX) {
        btnEl.disabled = false;
        containerEl.replaceChildren(el("div", { className: "cluster-alleles-note", textContent: allIndexError || "Could not load effector index." }));
        return;
      }
      const idx = window.OT3E_ALL_INDEX;
      const fams = idx.families, sps = idx.species, descs = idx.descriptions || [];
      const famSet = new Set(topFamilies || []);
      let matches = idx.rows.filter((r) => Math.abs(r[6] - qLen) <= 2);
      // Prioritize exact length & matching family, capped at 120 to keep browser snappy
      matches.sort((a, b) => {
        const aFam = famSet.has(fams[a[2]]) ? 0 : 1;
        const bFam = famSet.has(fams[b[2]]) ? 0 : 1;
        return (aFam - bFam) || (Math.abs(a[6] - qLen) - Math.abs(b[6] - qLen)) || (b[7] - a[7]);
      });
      if (!matches.length) {
        btnEl.disabled = false;
        containerEl.replaceChildren(el("div", { className: "cluster-alleles-note", textContent: "No T3SS-backed effectors have length " + (qLen - 2) + "–" + (qLen + 2) + " aa." }));
        return;
      }
      const totalMatched = matches.length;
      const capped = matches.length > 120;
      if (capped) matches = matches.slice(0, 120);

      const shardSet = Array.from(new Set(matches.map((r) => r[14])));
      let loaded = 0, nextSh = 0, active = 0;

      const startAlign = () => {
        const results = [];
        let mi = 0;
        const alignSlice = () => {
          const t0 = performance.now();
          while (mi < matches.length && (performance.now() - t0) < 22) {
            const m = matches[mi++];
            const bucket = window.OT3E_SHARDS && window.OT3E_SHARDS[m[14]];
            const rec = bucket && bucket[m[0]];
            if (!rec || !rec.seq) continue;
            const aln = window.OT3E_SIM.alignPair(queryStr, rec.seq);
            if (aln) {
              results.push({
                rid: m[0],
                name: m[1],
                family: fams[m[2]],
                species: sps[m[5]],
                desc: descs[m[15]] || "",
                len: m[6],
                asm: m[7],
                clusterRep: m[8],
                aln,
              });
            }
          }
          if (mi < matches.length) {
            containerEl.replaceChildren(el("div", { className: "cluster-alleles-note", textContent: "Aligning same-length alleles " + mi + " / " + matches.length + "…" }));
            setTimeout(alignSlice, 0);
            return;
          }
          results.sort((a, b) => (b.aln.identity - a.aln.identity) || (b.aln.rawScore - a.aln.rawScore));
          const top = results.slice(0, 20);
          const rowsEl = el("tbody", {}, top.map((it, k) => {
            const href = "effector.html?id=" + encodeURIComponent(it.rid);
            return el("tr", {}, [
              el("td", { className: "cell-num", textContent: k + 1 }),
              el("td", {}, [
                el("div", { className: "cell-title" }, el("a", { className: "effector-link mono", href, textContent: it.rid })),
                el("div", { className: "cell-sub", textContent: it.name + " (" + it.family + ")" + (it.desc && it.desc.toLowerCase() !== it.name.toLowerCase() ? " — " + it.desc : "") }),
              ]),
              el("td", { className: "cell-species", textContent: it.species }),
              el("td", { className: "cell-num", textContent: fmt(it.len) }),
              el("td", { className: "cell-num", textContent: it.aln.identity.toFixed(2) + "%" }),
              el("td", { className: "cell-num", textContent: it.aln.bits.toFixed(1) }),
              el("td", { className: "cell-num", textContent: it.aln.qCov.toFixed(0) + "%" }),
              el("td", { className: "cell-num", textContent: fmt(it.asm) }),
            ]);
          }));
          containerEl.replaceChildren(
            el("div", { className: "cluster-alleles-note", textContent: "Checked " + fmt(results.length) + " of " + fmt(totalMatched) + " T3SS-backed effectors with length " + (qLen - 2) + "–" + (qLen + 2) + " aa across ALL 55,435 records" + (capped ? " (prioritized top-hit families)" : "") + ". Ranked by % identity:" }),
            el("div", { className: "table-wrap" }, el("table", {}, [
              el("thead", {}, el("tr", {}, ["#", "Allele / RefSeq", "Species", "Len", "Identity", "Bits", "Q-cov", "Asm"].map((h) => el("th", { textContent: h })))),
              rowsEl,
            ]))
          );
          btnEl.disabled = false;
          btnEl.textContent = "Rescan ±2 aa alleles";
        };
        containerEl.replaceChildren(el("div", { className: "cluster-alleles-note", textContent: "Aligning same-length alleles 0 / " + matches.length + "…" }));
        setTimeout(alignSlice, 0);
      };

      const pumpShards = () => {
        if (loaded === shardSet.length) { startAlign(); return; }
        while (active < 6 && nextSh < shardSet.length) {
          const sh = shardSet[nextSh++];
          active++;
          loadShardScript(sh, () => {
            active--;
            loaded++;
            containerEl.replaceChildren(el("div", { className: "cluster-alleles-note", textContent: "Loading sequence shards " + loaded + " / " + shardSet.length + " for " + fmt(matches.length) + " same-length alleles…" }));
            pumpShards();
          });
        }
      };
      pumpShards();
    });
  }

  function jumpToAllEffectors(patch) {
    state.all.view = "effectors";
    state.all.family = patch.family || "";
    state.all.genus = patch.genus || "";
    state.all.cluster = patch.cluster || "";
    state.all.q = patch.q || "";
    state.all.page = 1;
    render();
  }

  function renderAllT3() {
    const s = DATA.allt3effectors.summary;
    const tsvMb = s.exported_t3ss_backed_tsv_bytes ? (s.exported_t3ss_backed_tsv_bytes / 1e6).toFixed(1) + " MB" : "3.8 MB";
    const faaMb = s.exported_t3ss_backed_fasta_bytes ? (s.exported_t3ss_backed_fasta_bytes / 1e6).toFixed(1) + " MB" : "19.3 MB";
    const totProt = s.genomes.total_proteome_proteins_scanned || 223530287;
    const protM = (totProt / 1e6).toFixed(1) + "M";
    const header = el("div", { className: "panel-header" }, [
      el("div", {}, [
        el("h2", { textContent: "AllT3Effectors — RefSeq pangenome repertoire" }),
        el("p", { className: "panel-desc", textContent: "Read-only pangenome index scanning " + fmt(totProt) + " total proteins across " + fmt(s.genomes.total_assemblies_harvested) + " RefSeq assemblies (Gammaproteobacteria, Betaproteobacteria, Alphaproteobacteria, Chlamydiota). Every T3SS-backed effector links to its own record page with metadata, cross-links, and FASTA sequence." }),
      ]),
      el("div", { className: "panel-actions" }, [
        el("a", {
          className: "btn btn-primary btn-sm",
          href: "../allt3effectors/data/allt3effectors_t3ss_backed.faa.gz",
          download: "allt3effectors_t3ss_backed.faa.gz",
          textContent: "Download FASTA.GZ (" + faaMb + ")",
        }),
        el("a", {
          className: "btn btn-sm",
          href: "../allt3effectors/data/allt3effectors_t3ss_backed.tsv.gz",
          download: "allt3effectors_t3ss_backed.tsv.gz",
          textContent: "Download TSV.GZ (" + tsvMb + ")",
        }),
      ]),
    ]);

    const strip = el("div", { className: "stat-strip" }, [
      el("div", { className: "stat-item" }, [el("div", { className: "stat-num", textContent: fmt(s.genomes.total_assemblies_harvested) }), el("div", { className: "stat-lbl", textContent: "RefSeq assemblies (" + protM + " proteins scanned)" })]),
      el("div", { className: "stat-item" }, [el("div", { className: "stat-num", textContent: fmt(s.effectors.t3ss_backed_protein_ids) }), el("div", { className: "stat-lbl", textContent: "T3SS-backed effectors (" + fmt(s.effectors.total_unique_protein_ids) + " total)" })]),
      el("div", { className: "stat-item" }, [el("div", { className: "stat-num", textContent: fmt(s.effectors.mmseqs_90_clusters) }), el("div", { className: "stat-lbl", textContent: "MMseqs2 90% sequence clusters" })]),
      el("div", { className: "stat-item" }, [el("div", { className: "stat-num", textContent: fmt(s.structural_annotations.foldseek_tm05_clusters) }), el("div", { className: "stat-lbl", textContent: "Foldseek clusters (" + fmt(s.structural_annotations.novel_folds_vs_pdb_tm_lt_05) + " novel vs PDB)" })]),
    ]);

    const charts = el("div", { className: "charts-row" }, [
      renderDistBlock("T3SS-backed effectors by host category", s.effectors.t3ss_backed_by_host_category, s.effectors.t3ss_backed_protein_ids, HOST_CLASS),
      renderDistBlock("Assemblies harvested by clade", s.genomes.by_clade, s.genomes.total_assemblies_harvested, {}),
    ]);

    const subTabs = el("div", { className: "sub-tabs" }, [
      el("button", { className: "sub-tab", type: "button", "aria-pressed": state.all.view === "effectors" ? "true" : "false", onclick: () => { state.all.view = "effectors"; state.all.page = 1; render(); }, textContent: "Effectors (" + fmt(s.effectors.t3ss_backed_protein_ids) + ")" }),
      el("button", { className: "sub-tab", type: "button", "aria-pressed": state.all.view === "families" ? "true" : "false", onclick: () => { state.all.view = "families"; state.all.page = 1; render(); }, textContent: "Families (" + fmt(DATA.allt3effectors.families.length) + ")" }),
      el("button", { className: "sub-tab", type: "button", "aria-pressed": state.all.view === "genera" ? "true" : "false", onclick: () => { state.all.view = "genera"; state.all.page = 1; render(); }, textContent: "Genera (" + fmt(DATA.allt3effectors.genera.length) + ")" }),
      el("button", { className: "sub-tab", type: "button", "aria-pressed": state.all.view === "structural" ? "true" : "false", onclick: () => { state.all.view = "structural"; state.all.page = 1; render(); }, textContent: "Structural clusters (" + fmt(DATA.allt3effectors.structural_clusters.length) + ")" }),
    ]);

    const searchIn = el("input", {
      className: "input",
      id: "all-search",
      type: "search",
      placeholder: state.all.view === "effectors" ? "Search WP_ accession, name, family, genus, species, UniProt, or cluster…" : "Filter table…",
      value: state.all.q,
    });
    searchIn.addEventListener("input", (e) => { state.all.q = e.target.value; state.all.page = 1; updateAllT3Table(); });

    const toolbarFields = [
      el("div", { className: "field field-grow" }, [el("label", { for: "all-search", textContent: "Search " + state.all.view }), searchIn]),
    ];

    if (state.all.view === "effectors") {
      const hostSel = el("select", { className: "select", id: "all-host" }, [
        el("option", { value: "", textContent: "All hosts" }),
        ...["plant", "animal", "symbiont", "other", "unclassified"].map((h) => el("option", { value: h, textContent: h, selected: state.all.host === h })),
      ]);
      hostSel.addEventListener("change", (e) => { state.all.host = e.target.value; state.all.page = 1; updateAllT3Table(); });
      const evSel = el("select", { className: "select", id: "all-ev" }, [
        el("option", { value: "", textContent: "All evidence" }),
        el("option", { value: "homology", textContent: "homology", selected: state.all.ev === "homology" }),
        el("option", { value: "predicted", textContent: "predicted", selected: state.all.ev === "predicted" }),
      ]);
      evSel.addEventListener("change", (e) => { state.all.ev = e.target.value; state.all.page = 1; updateAllT3Table(); });
      const flagSel = el("select", { className: "select", id: "all-flag" }, [
        el("option", { value: "", textContent: "All records" }),
        el("option", { value: "afdb", textContent: "Has AlphaFold model", selected: state.all.afdb === "1" }),
        el("option", { value: "novel", textContent: "Novel vs initial ref", selected: state.all.novelOnly === "1" }),
      ]);
      flagSel.addEventListener("change", (e) => {
        state.all.afdb = e.target.value === "afdb" ? "1" : "";
        state.all.novelOnly = e.target.value === "novel" ? "1" : "";
        state.all.page = 1;
        updateAllT3Table();
      });
      toolbarFields.push(
        el("div", { className: "field" }, [el("label", { for: "all-host", textContent: "Host category" }), hostSel]),
        el("div", { className: "field" }, [el("label", { for: "all-ev", textContent: "Evidence" }), evSel]),
        el("div", { className: "field" }, [el("label", { for: "all-flag", textContent: "Subset" }), flagSel])
      );
    } else if (state.all.view === "structural") {
      const novelSel = el("select", { className: "select", id: "all-novel" }, [
        el("option", { value: "", textContent: "All folds" }),
        el("option", { value: "1", textContent: "Novel vs PDB (TM < 0.5)", selected: state.all.novelOnly === "1" }),
      ]);
      novelSel.addEventListener("change", (e) => { state.all.novelOnly = e.target.value; state.all.page = 1; updateAllT3Table(); });
      toolbarFields.push(el("div", { className: "field" }, [el("label", { for: "all-novel", textContent: "PDB novelty" }), novelSel]));
    }

    const activeFilters = [];
    if (state.all.view === "effectors") {
      if (state.all.family) activeFilters.push(el("button", { className: "chip outline", type: "button", onclick: () => { state.all.family = ""; state.all.page = 1; render(); }, textContent: "Family: " + state.all.family + " ×" }));
      if (state.all.genus) activeFilters.push(el("button", { className: "chip outline", type: "button", onclick: () => { state.all.genus = ""; state.all.page = 1; render(); }, textContent: "Genus: " + state.all.genus + " ×" }));
      if (state.all.cluster) activeFilters.push(el("button", { className: "chip outline mono", type: "button", onclick: () => { state.all.cluster = ""; state.all.page = 1; render(); }, textContent: "Cluster: " + state.all.cluster + " ×" }));
    }
    const filterBanner = activeFilters.length ? el("div", { className: "filter-banner" }, [el("span", { textContent: "Active filter:" }), ...activeFilters]) : null;

    const toolbar = el("div", { className: "toolbar" }, toolbarFields);

    root.replaceChildren(
      header,
      strip,
      charts,
      subTabs,
      toolbar,
      filterBanner || "",
      el("div", { className: "result-bar", id: "all-res-bar" }),
      el("div", { className: "table-wrap", id: "all-table-wrap" }),
      el("div", { className: "pagination", id: "all-pag" })
    );
    updateAllT3Table();
  }

  function updateAllT3Table() {
    const q = state.all.q.trim().toLowerCase();
    const tw = document.getElementById("all-table-wrap");
    const rb = document.getElementById("all-res-bar");
    const pg = document.getElementById("all-pag");
    if (!tw || !rb || !pg) return;

    if (state.all.view === "effectors") {
      if (!window.OT3E_ALL_INDEX) {
        if (allIndexError) {
          rb.textContent = allIndexError;
          tw.replaceChildren(el("div", { className: "empty-state", textContent: allIndexError }));
          pg.replaceChildren();
          return;
        }
        rb.textContent = "Loading 55,435 effector index…";
        tw.replaceChildren(el("div", { className: "empty-state", textContent: "Loading searchable catalog of all 55,435 T3SS-backed effectors…" }));
        pg.replaceChildren();
        ensureAllIndex(() => {
          if (state.pillar === "allt3effectors" && state.all.view === "effectors") updateAllT3Table();
        });
        return;
      }

      const idx = window.OT3E_ALL_INDEX;
      const fams = idx.families;
      const hosts = idx.hosts;
      const gens = idx.genera;
      const sps = idx.species;
      const evs = idx.evidence;
      const descs = idx.descriptions || [];

      const hostTarget = state.all.host ? hosts.indexOf(state.all.host) : -1;
      const evTarget = state.all.ev ? evs.indexOf(state.all.ev) : -1;
      const famTarget = state.all.family ? fams.indexOf(state.all.family) : -1;
      const genTarget = state.all.genus ? gens.indexOf(state.all.genus) : -1;
      const clusterTarget = state.all.cluster || "";
      const wantAfdb = state.all.afdb === "1";
      const wantNovel = state.all.novelOnly === "1";

      const allRows = idx.rows;
      const rows = [];
      for (let i = 0; i < allRows.length; i++) {
        const r = allRows[i];
        if (state.all.host && r[3] !== hostTarget) continue;
        if (state.all.ev && r[10] !== evTarget) continue;
        if (state.all.family && r[2] !== famTarget) continue;
        if (state.all.genus && r[4] !== genTarget) continue;
        if (clusterTarget && r[8] !== clusterTarget) continue;
        if (wantAfdb && !r[12]) continue;
        if (wantNovel && !r[13]) continue;
        if (q) {
          const descStr = r.length > 15 ? (descs[r[15]] || "") : "";
          const hay = (r[0] + " " + r[1] + " " + fams[r[2]] + " " + gens[r[4]] + " " + sps[r[5]] + " " + r[8] + " " + r[11] + " " + descStr).toLowerCase();
          if (!hay.includes(q)) continue;
        }
        rows.push(r);
      }

      const totalPages = Math.max(1, Math.ceil(rows.length / state.all.pageSize));
      if (state.all.page > totalPages) state.all.page = totalPages;
      const start = (state.all.page - 1) * state.all.pageSize;
      const pageRows = rows.slice(start, start + state.all.pageSize);
      rb.textContent = "Showing " + fmt(pageRows.length) + " of " + fmt(rows.length) + " effectors (page " + state.all.page + " of " + fmt(totalPages) + "). Click any effector or WP_ accession to open its page and FASTA sequence.";

      if (!pageRows.length) {
        tw.replaceChildren(el("div", { className: "empty-state", textContent: "No effectors match the current filters." }));
        pg.replaceChildren();
        return;
      }

      const thead = el("thead", {}, el("tr", {}, ["Effector / RefSeq", "Family", "Species", "Host", "Len", "Asm", "90% cluster", "Links"].map((h) => el("th", { textContent: h }))));
      const tbody = el("tbody", {}, pageRows.map((r) => {
        const href = "effector.html?id=" + encodeURIComponent(r[0]);
        const descStr = r.length > 15 ? (descs[r[15]] || "") : "";
        const showDesc = descStr && q && descStr.toLowerCase().includes(q) && !r[1].toLowerCase().includes(q);
        return el("tr", { title: descStr || "" }, [
          el("td", {}, [
            el("div", { className: "cell-title" }, el("a", { className: "effector-link", href, textContent: r[1] })),
            el("div", { className: "cell-sub mono" }, el("a", { className: "effector-link", href, textContent: r[0] })),
            showDesc ? el("div", { className: "cell-sub", textContent: descStr }) : null,
          ]),
          el("td", {}, el("button", { className: "link-btn", type: "button", onclick: () => jumpToAllEffectors({ family: fams[r[2]] }), textContent: fams[r[2]] })),
          el("td", {}, el("div", { className: "cell-species", textContent: sps[r[5]] })),
          el("td", {}, el("span", { className: "chip " + (HOST_CLASS[hosts[r[3]]] || "general"), textContent: hosts[r[3]] })),
          el("td", { className: "cell-num", textContent: fmt(r[6]) }),
          el("td", { className: "cell-num", textContent: fmt(r[7]) }),
          el("td", {}, el("div", {}, [
            el("button", { className: "link-btn mono", type: "button", onclick: () => jumpToAllEffectors({ cluster: r[8] }), textContent: r[8] }),
            el("div", { className: "cell-sub", textContent: "n=" + fmt(r[9]) }),
          ])),
          el("td", {}, el("div", { className: "chip-row" }, [
            el("a", { className: "chip outline chip-link", href, textContent: "Page + FASTA" }),
            r[11] ? el("a", { className: "chip outline mono chip-link", href: "https://www.uniprot.org/uniprotkb/" + encodeURIComponent(r[11]), target: "_blank", rel: "noopener noreferrer", textContent: r[11] }) : null,
            r[12] ? el("span", { className: "chip badge-yes", textContent: "AFDB" }) : null,
          ])),
        ]);
      }));

      tw.replaceChildren(el("table", {}, [thead, tbody]));
      pg.replaceChildren(
        el("button", { className: "btn btn-sm", type: "button", disabled: state.all.page <= 1, textContent: "Previous", onclick: () => { state.all.page -= 1; updateAllT3Table(); } }),
        el("span", { textContent: state.all.page + " / " + fmt(totalPages) }),
        el("button", { className: "btn btn-sm", type: "button", disabled: state.all.page >= totalPages, textContent: "Next", onclick: () => { state.all.page += 1; updateAllT3Table(); } })
      );
      return;
    }

    let rows = [];
    if (state.all.view === "families") {
      rows = DATA.allt3effectors.families.filter((r) => !q || r.family.toLowerCase().includes(q) || (r.host_categories || []).join(" ").toLowerCase().includes(q));
    } else if (state.all.view === "genera") {
      rows = DATA.allt3effectors.genera.filter((r) => !q || r.genus.toLowerCase().includes(q) || (r.clades || []).join(" ").toLowerCase().includes(q));
    } else {
      rows = DATA.allt3effectors.structural_clusters.filter((r) => {
        if (state.all.novelOnly === "1" && !r.is_novel_vs_pdb) return false;
        if (q) {
          const hay = [r.cluster_rep, r.rep_name, r.rep_family, r.top_genera, r.fold_class, r.top_pdb_header].join(" ").toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });
    }

    const totalPages = Math.max(1, Math.ceil(rows.length / state.all.pageSize));
    if (state.all.page > totalPages) state.all.page = totalPages;
    const start = (state.all.page - 1) * state.all.pageSize;
    const pageRows = rows.slice(start, start + state.all.pageSize);
    rb.textContent = "Showing " + fmt(pageRows.length) + " of " + fmt(rows.length) + " " + (state.all.view === "structural" ? "structural clusters" : state.all.view) + " (page " + state.all.page + " of " + totalPages + ").";

    if (!pageRows.length) {
      tw.replaceChildren(el("div", { className: "empty-state", textContent: "No rows match the current filter." }));
      pg.replaceChildren();
      return;
    }

    let thead, tbody;
    if (state.all.view === "families") {
      thead = el("thead", {}, el("tr", {}, ["Family", "T3SS-backed", "Novel", "90% clusters", "Genera", "AFDB", "Host categories"].map((h) => el("th", { textContent: h }))));
      tbody = el("tbody", {}, pageRows.map((r) => el("tr", { className: "row-clickable", onclick: () => jumpToAllEffectors({ family: r.family }) }, [
        el("td", { className: "cell-title" }, el("a", { className: "effector-link", href: "#allt3effectors/family/" + encodeURIComponent(r.family), onclick: (e) => { e.preventDefault(); e.stopPropagation(); jumpToAllEffectors({ family: r.family }); }, textContent: r.family })),
        el("td", { className: "cell-num", textContent: fmt(r.t3ss_backed_proteins) }),
        el("td", { className: "cell-num", textContent: fmt(r.novel_t3ss_backed) }),
        el("td", { className: "cell-num", textContent: fmt(r.clusters_90) }),
        el("td", { className: "cell-num", textContent: fmt(r.genera_count) }),
        el("td", { className: "cell-num", textContent: fmt(r.afdb_models) }),
        el("td", {}, el("div", { className: "chip-row" }, (r.host_categories || []).map((h) => el("span", { className: "chip " + (HOST_CLASS[h] || "general"), textContent: h })))),
      ])));
    } else if (state.all.view === "genera") {
      thead = el("thead", {}, el("tr", {}, ["Genus", "T3SS-backed", "Novel", "90% clusters", "Families", "AFDB", "Host categories"].map((h) => el("th", { textContent: h }))));
      tbody = el("tbody", {}, pageRows.map((r) => el("tr", { className: "row-clickable", onclick: () => jumpToAllEffectors({ genus: r.genus }) }, [
        el("td", { className: "cell-species" }, el("a", { className: "effector-link", href: "#allt3effectors/genus/" + encodeURIComponent(r.genus), onclick: (e) => { e.preventDefault(); e.stopPropagation(); jumpToAllEffectors({ genus: r.genus }); }, textContent: r.genus })),
        el("td", { className: "cell-num", textContent: fmt(r.t3ss_backed_proteins) }),
        el("td", { className: "cell-num", textContent: fmt(r.novel_t3ss_backed) }),
        el("td", { className: "cell-num", textContent: fmt(r.clusters_90) }),
        el("td", { className: "cell-num", textContent: fmt(r.families_count) }),
        el("td", { className: "cell-num", textContent: fmt(r.afdb_models) }),
        el("td", {}, el("div", { className: "chip-row" }, (r.host_categories || []).map((h) => el("span", { className: "chip " + (HOST_CLASS[h] || "general"), textContent: h })))),
      ])));
    } else {
      thead = el("thead", {}, el("tr", {}, ["Cluster rep", "Size", "Len (aa)", "pLDDT", "Family / genera", "PDB status"].map((h) => el("th", { textContent: h }))));
      tbody = el("tbody", {}, pageRows.map((r) => {
        const repHref = r.rep_refseq_id ? "effector.html?id=" + encodeURIComponent(r.rep_refseq_id) : "";
        return el("tr", {}, [
          el("td", {}, [
            el("div", { className: "mono" }, repHref ? el("a", { className: "effector-link", href: repHref, textContent: r.rep_domain_id || r.cluster_rep }) : (r.rep_domain_id || r.cluster_rep)),
            el("div", { className: "cell-sub" }, repHref && r.rep_name ? el("a", { className: "effector-link", href: repHref, textContent: r.rep_name + " (" + r.rep_refseq_id + ")" }) : (r.rep_name || "")),
          ]),
          el("td", { className: "cell-num", textContent: fmt(r.cluster_size) }),
          el("td", { className: "cell-num", textContent: fmt(r.rep_dom_len) }),
          el("td", { className: "cell-num", textContent: r.rep_mean_plddt !== null ? Number(r.rep_mean_plddt).toFixed(1) : "—" }),
          el("td", {}, [el("div", { textContent: r.rep_family || "Unassigned" }), el("div", { className: "cell-sub", textContent: r.top_genera || "" })]),
          el("td", {}, el("div", { className: "chip-row" }, [
            r.is_novel_vs_pdb ? el("span", { className: "chip breakthrough", textContent: "Novel vs PDB" }) : el("span", { className: "chip outline mono", textContent: (r.top_pdb_target || "PDB") + (r.top_pdb_tmscore ? " TM " + Number(r.top_pdb_tmscore).toFixed(2) : "") }),
          ])),
        ]);
      }));
    }

    tw.replaceChildren(el("table", {}, [thead, tbody]));
    pg.replaceChildren(
      el("button", { className: "btn btn-sm", type: "button", disabled: state.all.page <= 1, textContent: "Previous", onclick: () => { state.all.page -= 1; updateAllT3Table(); } }),
      el("span", { textContent: state.all.page + " / " + totalPages }),
      el("button", { className: "btn btn-sm", type: "button", disabled: state.all.page >= totalPages, textContent: "Next", onclick: () => { state.all.page += 1; updateAllT3Table(); } })
    );
  }

  /* ================= SEQUENCE SIMILARITY SEARCH ================= */
  function fnv1a256(str) {
    let h = 2166136261 >>> 0;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    return (h & 0xff).toString(16).padStart(2, "0");
  }

  function ensureSimDb(onDone) {
    if (window.OT3E_SIM_DB) { onDone(); return; }
    simDbCallbacks.push(onDone);
    if (simDbLoading) return;
    simDbLoading = true;
    simDbError = "";
    const finish = (errMsg) => {
      if (!simDbLoading) return;
      simDbLoading = false;
      clearTimeout(timer);
      if (errMsg) simDbError = errMsg;
      const cbs = simDbCallbacks.slice();
      simDbCallbacks = [];
      cbs.forEach((fn) => fn());
    };
    const timer = setTimeout(() => {
      finish("Loading data/sim_db.js timed out after 30 s. Try refreshing or switching Target database to 'RefT3Effectors only'.");
    }, 30000);
    const sc = document.createElement("script");
    sc.src = "data/sim_db.js";
    sc.onload = () => finish("");
    sc.onerror = () => finish("Could not load data/sim_db.js.");
    document.head.appendChild(sc);
  }

  function prefillSimFromRefseq(rid) {
    const sh = fnv1a256(rid);
    window.OT3E_SHARDS = window.OT3E_SHARDS || {};
    const finish = () => {
      const rec = window.OT3E_SHARDS[sh] && window.OT3E_SHARDS[sh][rid];
      if (!rec || !rec.seq) {
        state.sim.error = "Could not preload sequence for " + rid + ".";
        if (state.pillar === "similarity") renderSimilarity();
        return;
      }
      const wrapped = rec.seq.match(/.{1,60}/g).join("\n");
      state.sim.query = ">" + rid + " " + rec.n + "|" + rec.hc + "|" + rec.sp.replace(/ /g, "_") + "\n" + wrapped;
      state.sim.error = "";
      if (state.pillar === "similarity") {
        renderSimilarity();
        executeSimilaritySearch();
      }
    };
    if (window.OT3E_SHARDS[sh]) { finish(); return; }
    state.sim.status = "Loading sequence for " + rid + "…";
    const sc = document.createElement("script");
    sc.src = "data/effectors/s_" + sh + ".js";
    sc.onload = finish;
    sc.onerror = () => {
      state.sim.status = "";
      state.sim.error = "Could not load shard s_" + sh + ".js for " + rid + ".";
      if (state.pillar === "similarity") renderSimilarity();
    };
    document.head.appendChild(sc);
  }

  function pickSimExamples() {
    const withSeq = (DATA.reft3effectors.items || []).filter((x) => x.aa_sequence && x.aa_sequence.length >= 120 && x.aa_sequence.length <= 650);
    const animal = withSeq.find((x) => x.interaction_mode === "pathogen_animal" && /ipa|sop|aex|yop/i.test(x.effector_name)) || withSeq.find((x) => x.interaction_mode === "pathogen_animal");
    const plant = withSeq.find((x) => x.interaction_mode === "pathogen_plant" && /avr|hop|xop|rip/i.test(x.effector_name)) || withSeq.find((x) => x.interaction_mode === "pathogen_plant");
    const symb = withSeq.find((x) => x.interaction_mode === "symbiont_mutualist");
    return [animal, plant, symb].filter(Boolean);
  }

  function executeSimilaritySearch() {
    if (!window.OT3E_SIM) {
      state.sim.error = "Similarity engine similarity.js is not loaded.";
      renderSimilarityResults();
      return;
    }
    const ta = document.getElementById("sim-query");
    if (ta) state.sim.query = ta.value;
    state.sim.error = "";
    const myToken = ++simRunToken;

    const runNow = () => {
      if (myToken !== simRunToken) return;
      state.sim.status = "Preparing query…";
      renderSimilarityResults();
      try {
        window.OT3E_SIM.runSimilaritySearchAsync({
          query: state.sim.query,
          target: state.sim.target,
          maxHits: Number(state.sim.maxHits),
          minBits: Number(state.sim.minBits),
          refItems: DATA.reft3effectors.items || [],
          simDb: window.OT3E_SIM_DB || null,
          isCancelled: () => myToken !== simRunToken,
          onProgress: (msg) => {
            if (myToken !== simRunToken) return;
            state.sim.status = msg;
            const out = document.getElementById("sim-results");
            if (out) out.replaceChildren(el("div", { className: "empty-state", textContent: msg }));
          },
          onDone: (out) => {
            if (myToken !== simRunToken) return;
            state.sim.status = "";
            if (out.error) {
              state.sim.result = null;
              state.sim.error = out.error;
            } else {
              state.sim.result = out;
            }
            renderSimilarityResults();
          },
        });
      } catch (err) {
        state.sim.status = "";
        state.sim.error = "Search error: " + String(err && err.message ? err.message : err);
        renderSimilarityResults();
      }
    };

    if ((state.sim.target === "both" || state.sim.target === "all") && !window.OT3E_SIM_DB) {
      state.sim.status = "Loading 12,590 MMseqs2 cluster representatives (8.7 MB, cached after first load)…";
      renderSimilarityResults();
      ensureSimDb(() => {
        if (myToken !== simRunToken) return;
        if (simDbError) {
          state.sim.status = "";
          state.sim.error = simDbError;
          renderSimilarityResults();
          return;
        }
        if (state.pillar === "similarity") setTimeout(runNow, 0);
      });
      return;
    }
    setTimeout(runNow, 0);
  }

  function renderSimilarityResults() {
    const out = document.getElementById("sim-results");
    if (!out) return;
    if (state.sim.status) {
      out.replaceChildren(el("div", { className: "empty-state", textContent: state.sim.status }));
      return;
    }
    if (state.sim.error) {
      out.replaceChildren(el("div", { className: "empty-state", textContent: state.sim.error }));
      return;
    }
    const res = state.sim.result;
    if (!res) {
      out.replaceChildren(el("div", { className: "empty-state", textContent: "Paste a protein FASTA sequence above or pick an example effector to run a client-side BLOSUM62 similarity search." }));
      return;
    }

    const summaryBar = el("div", { className: "result-bar" }, [
      "Query: " + res.queryHeader + " (" + fmt(res.queryLen) + " aa" + (res.truncated ? ", truncated at 2,500 aa" : "") + ") — screened " + fmt(res.screened) + " sequences, aligned " + fmt(res.aligned) + " with BLOSUM62 Smith-Waterman in " + fmt(res.elapsedMs) + " ms. " + fmt(res.hits.length) + " hit" + (res.hits.length === 1 ? "" : "s") + ".",
    ]);
    const sameLenWrap = el("div", { className: "cluster-alleles-wrap", hidden: "hidden" });
    const topFams = Array.from(new Set(res.hits.filter((h) => h.source === "AllT3Effectors").slice(0, 8).map((h) => h.family)));
    const sameLenBtn = (state.sim.target === "both" || state.sim.target === "all")
      ? el("button", {
          className: "btn btn-primary btn-sm",
          type: "button",
          style: "margin-top:0.5rem",
          textContent: "Find exact / same-length alleles (±2 aa across all 55,435)",
          onclick: () => scanSameLengthAlleles(state.sim.query, res.queryLen, topFams, sameLenWrap, sameLenBtn),
        })
      : null;
    const caveatBar = (state.sim.target === "both" || state.sim.target === "all")
      ? el("div", { className: "sim-caveat" }, [
          el("div", { textContent: "AllT3Effectors hits represent 90%-identity MMseqs2 cluster representatives (12,590 reps covering 55,435 T3SS-backed alleles). For highly repetitive families like TAL effectors (374 clusters), a 99.9% allele can hide inside a ~95–97% cluster — click below to check all same-length (±2 aa) alleles across all 55,435 records, or click 'Scan all alleles' on any hit." }),
          sameLenBtn,
        ])
      : null;

    if (!res.hits.length) {
      out.replaceChildren(summaryBar, el("div", { className: "empty-state", textContent: "No hits passed the current minimum bit score. Try lowering the threshold or switching to Both databases." }));
      return;
    }

    const list = el("div", {}, res.hits.map((h, i) => {
      const a = h.aln;
      const alnEl = el("pre", { className: "sim-aln-box", hidden: i > 0 ? "hidden" : null, textContent: a.alnText || "" });
      const metricsEl = el("div", { className: "sim-hit-metrics" }, [
        el("span", { textContent: "Bit score: " + a.bits.toFixed(1) + (a.banded ? " (banded)" : "") }),
        el("span", { textContent: "Raw BLOSUM62: " + fmt(a.rawScore) }),
        a.identity !== null ? el("span", { textContent: "Identity: " + a.identity.toFixed(1) + "% (" + a.ident + "/" + a.alnLen + ")" }) : null,
        a.positives !== null ? el("span", { textContent: "Positives: " + a.positives.toFixed(1) + "%" }) : null,
        a.qCov !== null ? el("span", { textContent: "Query cov: " + a.qCov.toFixed(0) + "% (" + a.qStart + "–" + a.qEnd + ")" }) : null,
        a.sCov !== null ? el("span", { textContent: "Subj cov: " + a.sCov.toFixed(0) + "% (" + a.sStart + "–" + a.sEnd + "/" + h.seqLen + ")" }) : el("span", { textContent: "Click Show alignment for % identity & coverage" }),
      ].filter(Boolean));
      const toggleBtn = el("button", {
        className: "btn btn-sm sim-hit-toggle",
        type: "button",
        textContent: i === 0 ? "Hide alignment" : "Show alignment",
        onclick: () => {
          const isHidden = alnEl.hasAttribute("hidden");
          if (isHidden) {
            if (!h.aln.alnText && h.subjSeq && window.OT3E_SIM && window.OT3E_SIM.alignPair) {
              const full = window.OT3E_SIM.alignPair(state.sim.query, h.subjSeq);
              if (full) {
                h.aln = full;
                alnEl.textContent = full.alnText;
                metricsEl.replaceChildren(
                  el("span", { textContent: "Bit score: " + full.bits.toFixed(1) + (full.banded ? " (banded)" : "") }),
                  el("span", { textContent: "Raw BLOSUM62: " + fmt(full.rawScore) }),
                  el("span", { textContent: "Identity: " + full.identity.toFixed(1) + "% (" + full.ident + "/" + full.alnLen + ")" }),
                  el("span", { textContent: "Positives: " + full.positives.toFixed(1) + "%" }),
                  el("span", { textContent: "Query cov: " + full.qCov.toFixed(0) + "% (" + full.qStart + "–" + full.qEnd + ")" }),
                  el("span", { textContent: "Subj cov: " + full.sCov.toFixed(0) + "% (" + full.sStart + "–" + full.sEnd + "/" + h.seqLen + ")" })
                );
              }
            }
            alnEl.removeAttribute("hidden");
            toggleBtn.textContent = "Hide alignment";
          } else {
            alnEl.setAttribute("hidden", "hidden");
            toggleBtn.textContent = "Show alignment";
          }
        },
      });
      const hostClass = h.source === "RefT3Effectors" ? (MODE_CLASS[h.host] || "general") : (HOST_CLASS[h.host] || "general");
      const idLink = el("a", { className: "effector-link mono", href: h.href, textContent: h.id });
      const nameLink = el("a", { className: "effector-link", href: h.href, textContent: h.name });

      const clusterWrap = el("div", { className: "cluster-alleles-wrap", hidden: "hidden" });
      const scanBtn = (h.source === "AllT3Effectors" && h.t3ssMembers > 1)
        ? el("button", {
            className: "btn btn-sm sim-hit-toggle",
            type: "button",
            textContent: "Scan all " + fmt(h.t3ssMembers) + " alleles",
            onclick: () => scanClusterAlleles(h.clusterRep, state.sim.query, clusterWrap, scanBtn),
          })
        : null;

      return el("article", { className: "sim-hit-details" }, [
        el("div", { className: "sim-hit-head" }, [
          el("div", {}, [
            el("span", { className: "cell-title" }, [String(i + 1) + ". ", nameLink]),
            " ",
            idLink,
            el("span", { className: "cell-sub cell-species", style: "margin-left:0.5rem", textContent: h.species }),
          ]),
          el("div", { className: "chip-row" }, [
            el("span", { className: "chip outline", textContent: h.source }),
            el("span", { className: "chip " + hostClass, textContent: MODE_LABEL[h.host] || h.host }),
            h.t3ssMembers > 0 ? el("a", { className: "chip badge-yes chip-link", href: "#allt3effectors/cluster/" + encodeURIComponent(h.clusterRep), textContent: "Cluster: " + fmt(h.t3ssMembers) + " T3SS-backed" }) : null,
            h.afdb ? el("span", { className: "chip outline", textContent: "AFDB" }) : null,
          ]),
        ]),
        metricsEl,
        el("div", { className: "panel-actions" }, [
          toggleBtn,
          scanBtn,
          el("a", { className: "btn btn-sm sim-hit-toggle", href: h.href, textContent: h.source === "AllT3Effectors" ? "Open effector page" : "Open RefT3Effectors record" }),
          h.uniprotId ? el("a", { className: "btn btn-sm sim-hit-toggle", href: "https://www.uniprot.org/uniprotkb/" + encodeURIComponent(h.uniprotId), target: "_blank", rel: "noopener noreferrer", textContent: "UniProt " + h.uniprotId }) : null,
        ].filter(Boolean)),
        alnEl,
        clusterWrap,
      ]);
    }));

    out.replaceChildren(summaryBar, caveatBar || "", sameLenWrap, list);
  }

  function renderSimilarity() {
    const header = el("div", { className: "panel-header" }, [
      el("div", {}, [
        el("h2", { textContent: "Sequence similarity search" }),
        el("p", { className: "panel-desc", textContent: "Runs entirely in your browser (zero server upload) using exact 4-mer + Murphy-10 5-mer seeding followed by BLOSUM62 affine-gap Smith-Waterman local alignment against RefT3Effectors (186 reviewed sequences) and 12,590 MMseqs2 90% cluster representatives covering all 55,435 T3SS-backed AllT3Effectors." }),
      ]),
      el("div", { className: "panel-meta", textContent: "Client-side BLOSUM62 (−11 / −1)" }),
    ]);

    const ta = el("textarea", {
      className: "sim-textarea",
      id: "sim-query",
      placeholder: ">query\nPaste a protein amino acid sequence or FASTA record…",
      spellcheck: "false",
    });
    ta.value = state.sim.query;
    ta.addEventListener("input", (e) => { state.sim.query = e.target.value; });

    const targetSel = el("select", { className: "select", id: "sim-target" }, [
      el("option", { value: "both", textContent: "Both (RefT3Effectors + AllT3Effectors)", selected: state.sim.target === "both" }),
      el("option", { value: "ref", textContent: "RefT3Effectors only (186 reviewed)", selected: state.sim.target === "ref" }),
      el("option", { value: "all", textContent: "AllT3Effectors clusters (12,590 reps)", selected: state.sim.target === "all" }),
    ]);
    targetSel.addEventListener("change", (e) => { state.sim.target = e.target.value; });

    const hitsSel = el("select", { className: "select", id: "sim-max" }, [
      el("option", { value: "15", textContent: "Top 15 / DB", selected: state.sim.maxHits === "15" }),
      el("option", { value: "25", textContent: "Top 25 / DB", selected: state.sim.maxHits === "25" }),
      el("option", { value: "50", textContent: "Top 50 / DB", selected: state.sim.maxHits === "50" }),
    ]);
    hitsSel.addEventListener("change", (e) => { state.sim.maxHits = e.target.value; });

    const bitsSel = el("select", { className: "select", id: "sim-bits" }, [
      el("option", { value: "30", textContent: "≥ 30 bits (sensitive)", selected: state.sim.minBits === "30" }),
      el("option", { value: "35", textContent: "≥ 35 bits (default)", selected: state.sim.minBits === "35" }),
      el("option", { value: "50", textContent: "≥ 50 bits", selected: state.sim.minBits === "50" }),
      el("option", { value: "80", textContent: "≥ 80 bits (strict)", selected: state.sim.minBits === "80" }),
    ]);
    bitsSel.addEventListener("change", (e) => { state.sim.minBits = e.target.value; });

    const runBtn = el("button", { className: "btn btn-primary", type: "button", textContent: "Search similarity", onclick: executeSimilaritySearch });
    const clearBtn = el("button", {
      className: "btn",
      type: "button",
      textContent: "Clear",
      onclick: () => {
        simRunToken++;
        state.sim.query = "";
        state.sim.result = null;
        state.sim.error = "";
        state.sim.status = "";
        ta.value = "";
        renderSimilarityResults();
      },
    });

    const examples = pickSimExamples();
    const exRow = el("div", { className: "sim-examples" }, [
      el("span", { textContent: "Try example:" }),
      ...examples.map((ex) => el("button", {
        className: "chip outline",
        type: "button",
        onclick: () => {
          const wrapped = ex.aa_sequence.match(/.{1,60}/g).join("\n");
          state.sim.query = ">" + ex.ref_id + " " + ex.effector_name + "|" + ex.interaction_mode + "\n" + wrapped;
          ta.value = state.sim.query;
          executeSimilaritySearch();
        },
        textContent: ex.effector_name + " (" + (MODE_LABEL[ex.interaction_mode] || ex.interaction_mode) + ")",
      })),
    ]);

    const form = el("div", { className: "sim-form" }, [
      el("label", { for: "sim-query", className: "section-heading", textContent: "Protein FASTA / amino acid sequence" }),
      ta,
      exRow,
      el("div", { className: "sim-controls" }, [
        el("div", { className: "field" }, [el("label", { for: "sim-target", textContent: "Target database" }), targetSel]),
        el("div", { className: "field" }, [el("label", { for: "sim-bits", textContent: "Min bit score" }), bitsSel]),
        el("div", { className: "field" }, [el("label", { for: "sim-max", textContent: "Max hits" }), hitsSel]),
        runBtn,
        clearBtn,
      ]),
    ]);

    const resWrap = el("div", { id: "sim-results", style: "margin-top:1.25rem" });
    root.replaceChildren(header, form, resWrap);
    renderSimilarityResults();
  }

  /* ================= INFO VIEWS: ABOUT, CITATIONS, TEAM ================= */
  function copyTextWithFeedback(btn, text, doneLabel) {
    const orig = btn.textContent;
    const finish = (msg) => {
      btn.textContent = msg;
      setTimeout(() => { btn.textContent = orig; }, 1600);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => finish(doneLabel), () => finish("Copy manually"));
    } else {
      finish("Copy manually");
    }
  }

  function downloadTextFile(filename, content, mime) {
    const blob = new Blob([content], { type: mime || "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 500);
  }

  function buildCitationEntries() {
    const tA = DATA.t3epedia.audit;
    const pA = DATA.t3epreprints.audit;
    const rA = DATA.reft3effectors.audit;
    const aS = DATA.allt3effectors.summary;
    const yr = "2026";
    return [
      {
        id: "opent3effectors",
        title: "OpenT3Effectors (Umbrella Portal & Archive)",
        scope: "Complete 4-pillar living-evidence release (" + RELEASE_VERSION + ", CC-BY-4.0 data, MIT code)",
        badge: "Zenodo DOI " + ZENODO_DOI,
        prose: "Kamoun, S., & OpenT3Effectors Community Curation Initiative (" + yr + "). OpenT3Effectors: A Living-Evidence Atlas of Bacterial Type III Secreted Effectors (v" + RELEASE_VERSION + ", 2026-12-30). Zenodo. " + ZENODO_URL,
        bibtex: "@dataset{kamoun_opent3effectors_2026,\n  author    = {Kamoun, Sophien and {OpenT3Effectors Community Curation Initiative}},\n  title     = {OpenT3Effectors: A Living-Evidence Atlas of Bacterial Type III Secreted Effectors (v" + RELEASE_VERSION + ", 2026-12-30)},\n  year      = {2026},\n  version   = {" + RELEASE_VERSION + "},\n  publisher = {Zenodo},\n  doi       = {" + ZENODO_DOI + "},\n  url       = {" + ZENODO_URL + "}\n}",
      },
      {
        id: "t3epedia",
        title: "T3Epedia (Peer-Reviewed Versions of Record)",
        scope: fmt(tA.curated_papers_total) + " papers, " + fmt(tA.total_verified_claims) + " provenance-verified atomic claims (1999–2026) + " + fmt(tA.foundational_credit_index_total || 0) + " credited non-OA first descriptions",
        badge: "Component of " + ZENODO_DOI,
        prose: "Kamoun, S., & OpenT3Effectors Community Curation Initiative (" + yr + "). T3Epedia: Curated Provenance-Verified Claims from Bacterial Type III Effector Literature (1999–2026, Release " + RELEASE_VERSION + "). In OpenT3Effectors, Zenodo. " + ZENODO_URL,
        bibtex: "@dataset{kamoun_t3epedia_2026,\n  author    = {Kamoun, Sophien and {OpenT3Effectors Community Curation Initiative}},\n  title     = {T3Epedia: Provenance-Verified Claims from Bacterial Type III Effector Literature (1999--2026)},\n  year      = {2026},\n  version   = {" + RELEASE_VERSION + "},\n  publisher = {Zenodo},\n  doi       = {" + ZENODO_DOI + "},\n  url       = {" + ZENODO_URL + "}\n}",
      },
      {
        id: "t3epreprints",
        title: "T3Epreprints (Active Tracker & Published Archive)",
        scope: fmt(pA.active_preprints_total) + " active preprints and " + fmt(pA.published_archive_total) + " archived published-in-journal records (v1 2024–2026)",
        badge: "Component of " + ZENODO_DOI,
        prose: "Kamoun, S., & OpenT3Effectors Community Curation Initiative (" + yr + "). T3Epreprints: Non-Punitive Living-Evidence Preprint Tracker for Bacterial Type III Effectors (Release " + RELEASE_VERSION + "). In OpenT3Effectors, Zenodo. " + ZENODO_URL,
        bibtex: "@dataset{kamoun_t3epreprints_2026,\n  author    = {Kamoun, Sophien and {OpenT3Effectors Community Curation Initiative}},\n  title     = {T3Epreprints: Non-Punitive Living-Evidence Preprint Tracker for Bacterial Type III Effectors},\n  year      = {2026},\n  version   = {" + RELEASE_VERSION + "},\n  publisher = {Zenodo},\n  doi       = {" + ZENODO_DOI + "},\n  url       = {" + ZENODO_URL + "}\n}",
      },
      {
        id: "reft3effectors",
        title: "RefT3Effectors (Experimentally Validated Reference Set)",
        scope: fmt(rA.total_reference_effectors) + " reference effectors across " + fmt(rA.unique_genera) + " genera (" + fmt(rA.with_uniprot_accession_and_sequence) + " UniProtKB/Swiss-Prot reviewed sequences)",
        badge: "Component of " + ZENODO_DOI,
        prose: "Kamoun, S., & OpenT3Effectors Community Curation Initiative (" + yr + "). RefT3Effectors: Reference Set of Experimentally Validated Bacterial Type III Effectors (Release " + RELEASE_VERSION + "). In OpenT3Effectors, Zenodo. " + ZENODO_URL,
        bibtex: "@dataset{kamoun_reft3effectors_2026,\n  author    = {Kamoun, Sophien and {OpenT3Effectors Community Curation Initiative}},\n  title     = {RefT3Effectors: Experimentally Validated Bacterial Type III Effectors},\n  year      = {2026},\n  version   = {" + RELEASE_VERSION + "},\n  publisher = {Zenodo},\n  doi       = {" + ZENODO_DOI + "},\n  url       = {" + ZENODO_URL + "}\n}",
      },
      {
        id: "allt3effectors",
        title: "AllT3Effectors (RefSeq Pangenome Repertoire)",
        scope: fmt(aS.effectors.t3ss_backed_protein_ids) + " T3SS-backed effectors across " + fmt(aS.genomes.total_assemblies_harvested) + " RefSeq assemblies and " + fmt(aS.structural_annotations.foldseek_tm05_clusters) + " Foldseek clusters",
        badge: "Component of " + ZENODO_DOI,
        prose: "Kamoun, S., & OpenT3Effectors Community Curation Initiative (" + yr + "). AllT3Effectors: Pan-Bacterial RefSeq Pangenome Repertoire of Type III Secreted Effectors (Release " + RELEASE_VERSION + "). In OpenT3Effectors, Zenodo. " + ZENODO_URL,
        bibtex: "@dataset{kamoun_allt3effectors_2026,\n  author    = {Kamoun, Sophien and {OpenT3Effectors Community Curation Initiative}},\n  title     = {AllT3Effectors: Pan-Bacterial RefSeq Pangenome Repertoire of Type III Secreted Effectors},\n  year      = {2026},\n  version   = {" + RELEASE_VERSION + "},\n  publisher = {Zenodo},\n  doi       = {" + ZENODO_DOI + "},\n  url       = {" + ZENODO_URL + "}\n}",
      },
    ];
  }

  function renderAbout() {
    const tA = DATA.t3epedia.audit;
    const pA = DATA.t3epreprints.audit;
    const rA = DATA.reft3effectors.audit;
    const aS = DATA.allt3effectors.summary;

    const header = el("div", { className: "panel-header" }, [
      el("div", {}, [
        el("h2", { textContent: "About OpenT3Effectors" }),
        el("p", { className: "panel-desc", textContent: "A zero-paywall, provenance-grounded Tier 2 living-evidence atlas under OpenLifeAtlas for bacterial Type III secreted effectors across all host kingdoms and symbiotic lifestyles." }),
      ]),
      el("div", { className: "panel-meta", textContent: "Release " + RELEASE_VERSION }),
    ]);

    const body = el("div", { className: "prose-stack" }, [
      el("section", { className: "prose-section" }, [
        el("h3", { textContent: "Living-evidence mission" }),
        el("p", {}, [
          "OpenT3Effectors moves bacterial effector curation from static PDFs to continuously updatable, machine-readable, provenance-verified claims — following the OpenLifeAtlas paradigm outlined in ",
          el("a", { href: "https://medium.com/classroom/from-static-pdfs-to-living-evidence-a163c95e3dd4", target: "_blank", rel: "noopener noreferrer", textContent: "From Static PDFs to Living Evidence" }),
          ". Every extracted experimental statement traces directly back to a specific source file, page number, verbatim quote, and normalized PDF bounding box.",
        ]),
        el("p", { textContent: "Bacterial Type III secretion system (T3SS) effectors are curated without host-kingdom or lifestyle bias: animal/human pathogens, plant pathogens, invertebrate/marine pathogens, and mutualistic symbionts (such as rhizobial nodulation outer proteins and endofungal TAL-like effectors) are treated as equally in scope. Flagellar structural proteins lacking non-flagellar effector translocation, non-T3SS secretion systems (T1SS, T2SS, T4SS, T5SS, T6SS, T7SS, T9SS), eukaryotic effectors, and false acronym hits are explicitly excluded." }),
      ]),

      el("section", { className: "prose-section" }, [
        el("h3", { textContent: "Four integrated pillars" }),
        el("div", { className: "two-col-editorial" }, [
          el("div", { className: "pillar-note" }, [
            el("h3", { textContent: "T3Epedia" }),
            el("p", { textContent: fmt(tA.curated_papers_total) + " contribution-selected peer-reviewed Versions of Record (1999–2026, no year quotas) carrying " + fmt(tA.total_verified_claims) + " verified atomic experimental claims, plus " + fmt(tA.foundational_credit_index_total || 0) + " credited non-OA Swiss-Prot first-description references." }),
            el("button", { className: "btn btn-sm", type: "button", textContent: "Open T3Epedia", onclick: () => switchPillar("t3epedia") }),
          ]),
          el("div", { className: "pillar-note" }, [
            el("h3", { textContent: "T3Epreprints" }),
            el("p", { textContent: fmt(pA.active_preprints_total) + " active preprints and " + fmt(pA.published_archive_total) + " archived published-in-journal records (v1 2024–2026), evaluated with strictly non-punitive, zero-numeric R1–R7 qualitative rules and multi-API graduation checks." }),
            el("button", { className: "btn btn-sm", type: "button", textContent: "Open T3Epreprints", onclick: () => switchPillar("t3epreprints") }),
          ]),
          el("div", { className: "pillar-note" }, [
            el("h3", { textContent: "RefT3Effectors" }),
            el("p", { textContent: fmt(rA.total_reference_effectors) + " experimentally validated reference effectors across " + fmt(rA.unique_genera) + " bacterial genera, integrating reviewed UniProtKB/Swiss-Prot sequences (" + fmt(rA.with_uniprot_accession_and_sequence) + ") and verified T3Epedia VoRs under a 7-criterion rubric." }),
            el("button", { className: "btn btn-sm", type: "button", textContent: "Open RefT3Effectors", onclick: () => switchPillar("reft3effectors") }),
          ]),
          el("div", { className: "pillar-note" }, [
            el("h3", { textContent: "AllT3Effectors" }),
            el("p", { textContent: "Read-only RefSeq pangenome repertoire scanning " + fmt(aS.genomes.total_proteome_proteins_scanned || 223530287) + " proteins across " + fmt(aS.genomes.total_assemblies_harvested) + " assemblies (" + fmt(aS.effectors.t3ss_backed_protein_ids) + " T3SS-backed effectors, " + fmt(aS.effectors.mmseqs_90_clusters) + " MMseqs2 90% clusters, " + fmt(aS.structural_annotations.foldseek_tm05_clusters) + " Foldseek clusters)." }),
            el("button", { className: "btn btn-sm", type: "button", textContent: "Open AllT3Effectors", onclick: () => switchPillar("allt3effectors") }),
          ]),
        ]),
      ]),

      el("section", { className: "prose-section" }, [
        el("h3", { textContent: "Verification, metadata separation, and non-punitive policy" }),
        el("ul", { className: "info-list" }, [
          el("li", { textContent: "Strict provenance gate: every claim record passes deterministic local-file verification with 0 rejected records, 0 ungrounded fields, and 0 missing PDF bounding boxes." }),
          el("li", { textContent: "Four separated metadata axes: bacterial_species (with strain/pathovar/serovar), interaction_mode, native_hosts, and assay_systems are always stored distinctly so heterologous assays are never confused with native-host evidence." }),
          el("li", { textContent: "Non-punitive preprint evaluation: reviews document only what each preprint accomplished, with automated linters enforcing 0 punitive phrases, 0 journal-prestige mentions, and 0 numeric 1–5 scores." }),
          el("li", { textContent: "Transparent exclusion accounting: every filtered preprint candidate is logged explicitly under E1–E7 (including unavailable full texts under E7_UNAVAILABLE_FULLTEXT)." }),
        ]),
      ]),
    ]);

    root.replaceChildren(header, body);
  }

  function renderCitations() {
    const entries = buildCitationEntries();
    const header = el("div", { className: "panel-header" }, [
      el("div", {}, [
        el("h2", { textContent: "Citations & Archives" }),
        el("p", { className: "panel-desc", textContent: "Copy-ready citation statements, BibTeX entries, Zenodo release archive metadata, licensing terms, and direct links to open static data exports." }),
      ]),
      el("div", { className: "panel-meta mono", textContent: ZENODO_DOI }),
    ]);

    const licenseSection = el("section", { className: "prose-section" }, [
      el("h3", { textContent: "Zenodo archive & licensing" }),
      el("p", {}, [
        "Curated datasets and review metadata are released under ",
        el("strong", { textContent: "CC-BY-4.0" }),
        " and scripts/portal code under ",
        el("strong", { textContent: "MIT" }),
        ". Version DOI (v" + RELEASE_VERSION + "): ",
        el("a", { href: ZENODO_URL, target: "_blank", rel: "noopener noreferrer", className: "mono", textContent: ZENODO_DOI }),
        ". Concept DOI (always latest): ",
        el("a", { href: ZENODO_CONCEPT_URL, target: "_blank", rel: "noopener noreferrer", className: "mono", textContent: ZENODO_CONCEPT_DOI }),
        " (single structure-preserving zip archive; raw third-party PDFs are excluded to respect publisher licenses). Always cite the underlying primary papers and preprints alongside OpenT3Effectors.",
      ]),
      el("div", { className: "citation-actions" }, [
        el("button", {
          className: "btn btn-primary btn-sm",
          type: "button",
          textContent: "Download all BibTeX (.bib)",
          onclick: () => {
            const bundle = entries.map((e) => e.bibtex).join("\n\n") + "\n";
            downloadTextFile("opent3effectors-" + RELEASE_VERSION + ".bib", bundle, "application/x-bibtex;charset=utf-8");
          },
        }),
        el("a", { className: "btn btn-sm", href: "../CITATION.cff", download: "CITATION.cff", textContent: "Download CITATION.cff" }),
        el("a", { className: "btn btn-sm", href: "../LICENSE", textContent: "View LICENSE" }),
      ]),
    ]);

    const citeList = el(
      "section",
      { className: "prose-section" },
      [
        el("h3", { textContent: "How to cite each pillar" }),
        ...entries.map((item) => {
          const copyProseBtn = el("button", { className: "btn btn-primary btn-sm", type: "button", textContent: "Copy citation" });
          copyProseBtn.addEventListener("click", () => copyTextWithFeedback(copyProseBtn, item.prose, "Copied citation"));
          const copyBibBtn = el("button", { className: "btn btn-sm", type: "button", textContent: "Copy BibTeX" });
          copyBibBtn.addEventListener("click", () => copyTextWithFeedback(copyBibBtn, item.bibtex, "Copied BibTeX"));
          return el("article", { className: "citation-item" }, [
            el("div", { className: "citation-head" }, [
              el("h4", { textContent: item.title }),
              el("span", { className: "chip outline mono", textContent: item.badge }),
            ]),
            el("div", { className: "citation-scope", textContent: item.scope }),
            el("p", { className: "citation-prose", textContent: item.prose }),
            el("pre", { className: "bibtex-block", textContent: item.bibtex }),
            el("div", { className: "citation-actions" }, [copyProseBtn, copyBibBtn]),
          ]);
        }),
      ]
    );

    const exports = [
      ["T3Epedia VoRs & verified claims (JSON)", "../t3epedia/data/t3epedia_papers.json"],
      ["T3Epedia foundational credit index (JSON)", "../t3epedia/data/foundational_credit_index.json"],
      ["T3Epreprints active (JSON)", "../t3epreprints/data/t3epreprints_active.json"],
      ["T3Epreprints published archive (JSON)", "../t3epreprints/data/t3epreprints_archive.json"],
      ["T3Epreprints exclusion audit (JSON)", "../t3epreprints/data/t3epreprints_excluded.json"],
      ["RefT3Effectors catalog (JSON)", "../reft3effectors/data/reft3effectors.json"],
      ["RefT3Effectors protein sequences (FASTA)", "../reft3effectors/data/reft3effectors.fasta"],
      ["AllT3Effectors T3SS-backed catalog (TSV.GZ)", "../allt3effectors/data/allt3effectors_t3ss_backed.tsv.gz"],
      ["AllT3Effectors T3SS-backed sequences (FASTA.GZ)", "../allt3effectors/data/allt3effectors_t3ss_backed.faa.gz"],
      ["AllT3Effectors families summary (JSON)", "../allt3effectors/data/allt3effectors_families.json"],
      ["AllT3Effectors genera summary (JSON)", "../allt3effectors/data/allt3effectors_genera.json"],
      ["AllT3Effectors structural clusters (JSON)", "../allt3effectors/data/allt3effectors_structural_clusters.json"],
    ];

    const exportSection = el("section", { className: "prose-section" }, [
      el("h3", { textContent: "Direct open data exports" }),
      el(
        "div",
        { className: "export-grid" },
        exports.map(([label, href]) =>
          el("div", { className: "export-row" }, [
            el("span", { textContent: label }),
            el("a", { href, download: "", textContent: "Open" }),
          ])
        )
      ),
    ]);

    const refSection = el("section", { className: "prose-section" }, [
      el("h3", { textContent: "Methodological & paradigm references" }),
      el("p", {}, [
        "Kourelis, J., Sakai, T., Adachi, H., & Kamoun, S. (2021). RefPlantNLR is a comprehensive collection of experimentally validated plant disease resistance proteins from the NLR family. ",
        el("em", { textContent: "PLOS Biology" }),
        ", 19(10), e3001124. ",
        el("a", { href: "https://doi.org/10.1371/journal.pbio.3001124", target: "_blank", rel: "noopener noreferrer", textContent: "10.1371/journal.pbio.3001124" }),
      ]),
      el("p", {}, [
        "Kamoun, S. (2026). ",
        el("a", { href: "https://medium.com/classroom/from-static-pdfs-to-living-evidence-a163c95e3dd4", target: "_blank", rel: "noopener noreferrer", textContent: "From Static PDFs to Living Evidence" }),
        " (OpenLifeAtlas living-evidence framework).",
      ]),
    ]);

    root.replaceChildren(header, el("div", { className: "prose-stack" }, [licenseSection, citeList, exportSection, refSection]));
  }

  function renderTeam() {
    const header = el("div", { className: "panel-header" }, [
      el("div", {}, [
        el("h2", { textContent: "Team & Stewardship" }),
        el("p", { className: "panel-desc", textContent: "Open community curation within the Kamoun Lab stewardship context, guided by DORA and CoARA responsible research assessment principles." }),
      ]),
      el("div", { className: "panel-meta", textContent: "OpenLifeAtlas Tier 2" }),
    ]);

    const teamSection = el("section", { className: "prose-section" }, [
      el("h3", { textContent: "Stewardship & contributors" }),
      el("p", { textContent: "OpenT3Effectors is developed as a zero-paywall community curation resource hosted within the OpenLifeAtlas framework, spanning bacterial effector researchers across plant pathology, animal and human cellular microbiology, invertebrate pathology, and symbiosis." }),
      el("div", { className: "team-row" }, [
        el("article", { className: "team-entry" }, [
          el("h3", { textContent: "Sophien Kamoun" }),
          el("div", { className: "team-role", textContent: "Group Leader, Stewardship Contact" }),
          el("div", { className: "team-affil", textContent: "The Sainsbury Laboratory, Norwich, UK" }),
          el("div", { className: "team-links" }, [
            el("a", { href: "https://www.tsl.ac.uk/about/people/sophien-kamoun", target: "_blank", rel: "noopener noreferrer", textContent: "TSL Profile" }),
            el("a", { href: "https://www.tsl.ac.uk/our-work/scientific-groups/sophien-kamoun-group", target: "_blank", rel: "noopener noreferrer", textContent: "Kamoun Group" }),
            el("a", { href: "mailto:Sophien.Kamoun@tsl.ac.uk", textContent: "Email" }),
          ]),
        ]),
        el("article", { className: "team-entry" }, [
          el("h3", { textContent: "Sebastian Schornack" }),
          el("div", { className: "team-role", textContent: "Research Professor, Collaborator" }),
          el("div", { className: "team-affil", textContent: "The Sainsbury Laboratory Cambridge University (SLCU), Cambridge, UK" }),
          el("div", { className: "team-links" }, [
            el("a", { href: "https://www.slcu.cam.ac.uk/people/schornack-sebastian", target: "_blank", rel: "noopener noreferrer", textContent: "SLCU Profile" }),
            el("a", { href: "http://www.schornacklab.net", target: "_blank", rel: "noopener noreferrer", textContent: "Schornack Group" }),
            el("a", { href: "mailto:sebastian.schornack@slcu.cam.ac.uk", textContent: "Email" }),
          ]),
        ]),
        el("article", { className: "team-entry" }, [
          el("h3", { textContent: "Community Contributors" }),
          el("div", { className: "team-role", textContent: "Open Curation Initiative" }),
          el("div", { className: "team-affil", textContent: "Pan-kingdom bacterial Type III effector researchers and curators" }),
          el("p", { style: "font-size:0.9rem;margin-top:0.5rem", textContent: "Contributors across plant, animal, invertebrate, marine, and rhizobial/endofungal symbiosis systems who verify claims, propose missing effectors, and report taxonomy or graduation updates." }),
        ]),
      ]),
    ]);

    const principlesSection = el("section", { className: "prose-section" }, [
      el("h3", { textContent: "Editorial & assessment commitments" }),
      el("ul", { className: "info-list" }, [
        el("li", { textContent: "Evidence over venue: journal names appear strictly as bibliographic metadata, never as proxies for scientific rigor or impact." }),
        el("li", { textContent: "Non-punitive evaluation: preprint reviews summarize accomplished evidence, assays, and datasets without criticizing omitted experiments or assigning numeric 1–5 scores." }),
        el("li", { textContent: "Traceable provenance: every curated claim cites a specific file, page number, and verbatim quote, with automated zero-rejection verification." }),
        el("li", { textContent: "Zero-paywall open archiving: datasets carry CC-BY-4.0, scripts and portal code carry MIT, and release snapshots are archived on Zenodo under version DOI " + ZENODO_DOI + " (concept DOI " + ZENODO_CONCEPT_DOI + ")." }),
      ]),
    ]);

    const contributeSection = el("section", { className: "prose-section" }, [
      el("h3", { textContent: "Reporting corrections or proposing additions" }),
      el("p", { textContent: "When reporting a correction or proposing a new bacterial T3SS effector record, please include:" }),
      el("ul", { className: "info-list" }, [
        el("li", { textContent: "The record identifier (paper_id, preprint_id, ref_id, or RefSeq WP_ accession) and primary DOI." }),
        el("li", { textContent: "The specific field requiring revision (for example, bacterial_species, strain/pathovar/serovar, interaction_mode, native_hosts vs. assay_systems, accession, or graduation status)." }),
        el("li", { textContent: "The verbatim supporting excerpt, figure/table locator, or database accession." }),
      ]),
    ]);

    root.replaceChildren(header, el("div", { className: "prose-stack" }, [teamSection, principlesSection, contributeSection]));
  }

  function render() {
    if (state.pillar === "t3epedia") renderT3Epedia();
    else if (state.pillar === "t3epreprints") renderT3Epreprints();
    else if (state.pillar === "reft3effectors") renderRefT3();
    else if (state.pillar === "allt3effectors") renderAllT3();
    else if (state.pillar === "similarity") renderSimilarity();
    else if (state.pillar === "about") renderAbout();
    else if (state.pillar === "citations") renderCitations();
    else if (state.pillar === "team") renderTeam();
  }

  initHeaderKPIs();
  if (!applyHashRoute(window.location.hash)) {
    render();
  }
})();
