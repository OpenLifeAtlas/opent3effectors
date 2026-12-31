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

  const state = {
    pillar: "t3epedia",
    t3e: { q: "", year: "", mode: "", sort: "year_desc" },
    pre: { lifecycle: "active", q: "", mode: "", rank: "", qtier: "", sort: "rank_date" },
    ref: { q: "", mode: "", source: "", criterion: "", hasSeq: "", sort: "name_asc" },
    all: { view: "families", q: "", host: "", novelOnly: "", page: 1, pageSize: 50 },
  };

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
    document.getElementById("kpi-t3epedia-sub").textContent = fmt(tA.total_verified_claims) + " verified claims (2018–2026)";

    document.getElementById("kpi-t3epreprints").textContent = fmt(pA.active_preprints_total);
    document.getElementById("kpi-t3epreprints-sub").textContent = "active (" + fmt(pA.published_archive_total) + " archived in journals)";

    document.getElementById("kpi-reft3effectors").textContent = fmt(rA.total_reference_effectors);
    document.getElementById("kpi-reft3effectors-sub").textContent = fmt(rA.unique_genera) + " genera, " + fmt(rA.with_uniprot_accession_and_sequence) + " UniProt seqs";

    document.getElementById("kpi-allt3effectors").textContent = fmt(aS.effectors.t3ss_backed_protein_ids);
    document.getElementById("kpi-allt3effectors-sub").textContent = "T3SS-backed across " + fmt(aS.genomes.total_assemblies_harvested) + " genomes";

    document.getElementById("footer-stamp").textContent =
      "Bundle generated " + DATA.generated_at_utc + ". Verify individual paper licenses before downstream reuse.";
  }

  function switchPillar(pillar) {
    state.pillar = pillar;
    for (const btn of document.querySelectorAll(".nav-tab")) {
      btn.setAttribute("aria-selected", btn.dataset.pillar === pillar ? "true" : "false");
    }
    if (window.location.hash !== "#" + pillar) {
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
  window.addEventListener("hashchange", () => {
    const nh = (window.location.hash || "").slice(1);
    if (["t3epedia", "t3epreprints", "reft3effectors", "allt3effectors", "about", "citations", "team"].includes(nh) && nh !== state.pillar) {
      switchPillar(nh);
    }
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
          const niceLabel = CRIT_LABEL[k] || MODE_LABEL[k] || k;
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
      [modeChip(p.interaction_mode), el("span", { className: "chip outline tabular", textContent: p.pub_year }), el("span", { className: "chip badge-yes", textContent: "verified PDF claims" })],
      [dl, claimsWrap]
    );
  }

  function renderT3Epedia() {
    const a = DATA.t3epedia.audit;
    const papers = DATA.t3epedia.papers;
    const q = state.t3e.q.trim().toLowerCase();

    const filtered = papers.filter((p) => {
      if (state.t3e.year && String(p.pub_year) !== state.t3e.year) return false;
      if (state.t3e.mode && p.interaction_mode !== state.t3e.mode) return false;
      if (q) {
        const hay = [
          p.paper_id, p.title, p.bacterial_species, p.journal,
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
      return (y.pub_year - x.pub_year) || x.paper_id.localeCompare(y.paper_id);
    });

    const header = el("div", { className: "panel-header" }, [
      el("div", {}, [
        el("h2", { textContent: "T3Epedia — peer-reviewed Versions of Record" }),
        el("p", { className: "panel-desc", textContent: "Atomic primary experimental claims extracted strictly from Results, figures, and tables across a contiguous modern window (2018–2026) with verified PDF bounding-box provenance." }),
      ]),
      el("div", { className: "panel-meta", textContent: "0 rejected, 0 missing boxes, 0 empty years" }),
    ]);

    const charts = el("div", { className: "charts-row" }, [
      renderYearChart("Papers per publication year (2018–2026, zero gaps)", a.by_year),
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
    ]);
    sortSel.addEventListener("change", (e) => { state.t3e.sort = e.target.value; render(); });

    const toolbar = el("div", { className: "toolbar" }, [
      el("div", { className: "field field-grow" }, [el("label", { for: "t3e-search", textContent: "Search" }), searchIn]),
      el("div", { className: "field" }, [el("label", { for: "t3e-year", textContent: "Year" }), yrSel]),
      el("div", { className: "field" }, [el("label", { for: "t3e-mode", textContent: "Interaction mode" }), modeSel]),
      el("div", { className: "field" }, [el("label", { for: "t3e-sort", textContent: "Sort" }), sortSel]),
    ]);

    const resBar = el("div", { className: "result-bar", id: "t3e-res-bar" });
    const wrap = el("div", { className: "table-wrap", id: "t3e-table-wrap" });

    root.replaceChildren(header, charts, toolbar, resBar, wrap);
    updateT3ETable();
  }

  function updateT3ETable() {
    const papers = DATA.t3epedia.papers;
    const q = state.t3e.q.trim().toLowerCase();
    const filtered = papers.filter((p) => {
      if (state.t3e.year && String(p.pub_year) !== state.t3e.year) return false;
      if (state.t3e.mode && p.interaction_mode !== state.t3e.mode) return false;
      if (q) {
        const hay = [
          p.paper_id, p.title, p.bacterial_species, p.journal,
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
              el("div", { className: "cell-sub", textContent: p.paper_id + (p.journal ? ", " + p.journal : "") }),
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
      pg ? el("dd", { className: "mono", textContent: pg.refseq_id + ", " + fmt(pg.assembly_count) + " assemblies, cluster " + pg.mmseqs_cluster_rep + " (n=" + fmt(pg.mmseqs_cluster_size) + ")" }) : null,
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
      bodyNodes.push(
        el("div", {}, [
          el("div", { style: "display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem" }, [
            el("span", { className: "section-heading", style: "margin:0", textContent: "Protein sequence (" + r.seq_len + " aa)" }),
            copyBtn,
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
  function renderAllT3() {
    const s = DATA.allt3effectors.summary;
    const header = el("div", { className: "panel-header" }, [
      el("div", {}, [
        el("h2", { textContent: "AllT3Effectors — RefSeq pangenome repertoire" }),
        el("p", { className: "panel-desc", textContent: "Read-only pangenome index across Gammaproteobacteria, Betaproteobacteria, Alphaproteobacteria, and Chlamydiota, clustered at 90% sequence identity and annotated with AlphaFold DB structural units." }),
      ]),
      el("a", {
        className: "btn btn-sm",
        href: "../allt3effectors/data/allt3effectors_t3ss_backed.tsv.gz",
        download: "allt3effectors_t3ss_backed.tsv.gz",
        textContent: "Download TSV.GZ (3.7 MB)",
      }),
    ]);

    const strip = el("div", { className: "stat-strip" }, [
      el("div", { className: "stat-item" }, [el("div", { className: "stat-num", textContent: fmt(s.genomes.total_assemblies_harvested) }), el("div", { className: "stat-lbl", textContent: "RefSeq assemblies harvested" })]),
      el("div", { className: "stat-item" }, [el("div", { className: "stat-num", textContent: fmt(s.effectors.t3ss_backed_protein_ids) }), el("div", { className: "stat-lbl", textContent: "T3SS-backed effectors (" + fmt(s.effectors.total_unique_protein_ids) + " total)" })]),
      el("div", { className: "stat-item" }, [el("div", { className: "stat-num", textContent: fmt(s.effectors.mmseqs_90_clusters) }), el("div", { className: "stat-lbl", textContent: "MMseqs2 90% sequence clusters" })]),
      el("div", { className: "stat-item" }, [el("div", { className: "stat-num", textContent: fmt(s.structural_annotations.foldseek_tm05_clusters) }), el("div", { className: "stat-lbl", textContent: "Foldseek clusters (" + fmt(s.structural_annotations.novel_folds_vs_pdb_tm_lt_05) + " novel vs PDB)" })]),
    ]);

    const charts = el("div", { className: "charts-row" }, [
      renderDistBlock("T3SS-backed effectors by host category", s.effectors.t3ss_backed_by_host_category, s.effectors.t3ss_backed_protein_ids, HOST_CLASS),
      renderDistBlock("Assemblies harvested by clade", s.genomes.by_clade, s.genomes.total_assemblies_harvested, {}),
    ]);

    const subTabs = el("div", { className: "sub-tabs" }, [
      el("button", { className: "sub-tab", type: "button", "aria-pressed": state.all.view === "families" ? "true" : "false", onclick: () => { state.all.view = "families"; state.all.page = 1; render(); }, textContent: "Families (" + fmt(DATA.allt3effectors.families.length) + ")" }),
      el("button", { className: "sub-tab", type: "button", "aria-pressed": state.all.view === "genera" ? "true" : "false", onclick: () => { state.all.view = "genera"; state.all.page = 1; render(); }, textContent: "Genera (" + fmt(DATA.allt3effectors.genera.length) + ")" }),
      el("button", { className: "sub-tab", type: "button", "aria-pressed": state.all.view === "structural" ? "true" : "false", onclick: () => { state.all.view = "structural"; state.all.page = 1; render(); }, textContent: "Structural clusters (" + fmt(DATA.allt3effectors.structural_clusters.length) + ")" }),
    ]);

    const searchIn = el("input", { className: "input", id: "all-search", type: "search", placeholder: "Filter table…", value: state.all.q });
    searchIn.addEventListener("input", (e) => { state.all.q = e.target.value; state.all.page = 1; updateAllT3Table(); });

    const novelSel = state.all.view === "structural"
      ? el("select", { className: "select", id: "all-novel" }, [
          el("option", { value: "", textContent: "All folds" }),
          el("option", { value: "1", textContent: "Novel vs PDB (TM < 0.5)", selected: state.all.novelOnly === "1" }),
        ])
      : null;
    if (novelSel) novelSel.addEventListener("change", (e) => { state.all.novelOnly = e.target.value; state.all.page = 1; updateAllT3Table(); });

    const toolbar = el("div", { className: "toolbar" }, [
      el("div", { className: "field field-grow" }, [el("label", { for: "all-search", textContent: "Search " + state.all.view }), searchIn]),
      novelSel ? el("div", { className: "field" }, [el("label", { for: "all-novel", textContent: "PDB novelty" }), novelSel]) : null,
    ].filter(Boolean));

    root.replaceChildren(
      header,
      strip,
      charts,
      subTabs,
      toolbar,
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
      tbody = el("tbody", {}, pageRows.map((r) => el("tr", {}, [
        el("td", { className: "cell-title", textContent: r.family }),
        el("td", { className: "cell-num", textContent: fmt(r.t3ss_backed_proteins) }),
        el("td", { className: "cell-num", textContent: fmt(r.novel_t3ss_backed) }),
        el("td", { className: "cell-num", textContent: fmt(r.clusters_90) }),
        el("td", { className: "cell-num", textContent: fmt(r.genera_count) }),
        el("td", { className: "cell-num", textContent: fmt(r.afdb_models) }),
        el("td", {}, el("div", { className: "chip-row" }, (r.host_categories || []).map((h) => el("span", { className: "chip " + (HOST_CLASS[h] || "general"), textContent: h })))),
      ])));
    } else if (state.all.view === "genera") {
      thead = el("thead", {}, el("tr", {}, ["Genus", "T3SS-backed", "Novel", "90% clusters", "Families", "AFDB", "Host categories"].map((h) => el("th", { textContent: h }))));
      tbody = el("tbody", {}, pageRows.map((r) => el("tr", {}, [
        el("td", { className: "cell-species", textContent: r.genus }),
        el("td", { className: "cell-num", textContent: fmt(r.t3ss_backed_proteins) }),
        el("td", { className: "cell-num", textContent: fmt(r.novel_t3ss_backed) }),
        el("td", { className: "cell-num", textContent: fmt(r.clusters_90) }),
        el("td", { className: "cell-num", textContent: fmt(r.families_count) }),
        el("td", { className: "cell-num", textContent: fmt(r.afdb_models) }),
        el("td", {}, el("div", { className: "chip-row" }, (r.host_categories || []).map((h) => el("span", { className: "chip " + (HOST_CLASS[h] || "general"), textContent: h })))),
      ])));
    } else {
      thead = el("thead", {}, el("tr", {}, ["Cluster rep", "Size", "Len (aa)", "pLDDT", "Family / genera", "PDB status"].map((h) => el("th", { textContent: h }))));
      tbody = el("tbody", {}, pageRows.map((r) => el("tr", {}, [
        el("td", {}, [el("div", { className: "mono", textContent: r.rep_domain_id || r.cluster_rep }), el("div", { className: "cell-sub", textContent: r.rep_name || "" })]),
        el("td", { className: "cell-num", textContent: fmt(r.cluster_size) }),
        el("td", { className: "cell-num", textContent: fmt(r.rep_dom_len) }),
        el("td", { className: "cell-num", textContent: r.rep_mean_plddt !== null ? Number(r.rep_mean_plddt).toFixed(1) : "—" }),
        el("td", {}, [el("div", { textContent: r.rep_family || "Unassigned" }), el("div", { className: "cell-sub", textContent: r.top_genera || "" })]),
        el("td", {}, el("div", { className: "chip-row" }, [
          r.is_novel_vs_pdb ? el("span", { className: "chip breakthrough", textContent: "Novel vs PDB" }) : el("span", { className: "chip outline mono", textContent: (r.top_pdb_target || "PDB") + (r.top_pdb_tmscore ? " TM " + Number(r.top_pdb_tmscore).toFixed(2) : "") }),
        ])),
      ])));
    }

    tw.replaceChildren(el("table", {}, [thead, tbody]));
    pg.replaceChildren(
      el("button", { className: "btn btn-sm", type: "button", disabled: state.all.page <= 1, textContent: "Previous", onclick: () => { state.all.page -= 1; updateAllT3Table(); } }),
      el("span", { textContent: state.all.page + " / " + totalPages }),
      el("button", { className: "btn btn-sm", type: "button", disabled: state.all.page >= totalPages, textContent: "Next", onclick: () => { state.all.page += 1; updateAllT3Table(); } })
    );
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
        scope: fmt(tA.curated_papers_total) + " papers, " + fmt(tA.total_verified_claims) + " provenance-verified atomic claims (2018–2026)",
        badge: "Component of " + ZENODO_DOI,
        prose: "Kamoun, S., & OpenT3Effectors Community Curation Initiative (" + yr + "). T3Epedia: Curated Provenance-Verified Claims from Modern Bacterial Type III Effector Literature (2018–2026, Release " + RELEASE_VERSION + "). In OpenT3Effectors, Zenodo. " + ZENODO_URL,
        bibtex: "@dataset{kamoun_t3epedia_2026,\n  author    = {Kamoun, Sophien and {OpenT3Effectors Community Curation Initiative}},\n  title     = {T3Epedia: Provenance-Verified Claims from Bacterial Type III Effector Literature (2018--2026)},\n  year      = {2026},\n  version   = {" + RELEASE_VERSION + "},\n  publisher = {Zenodo},\n  doi       = {" + ZENODO_DOI + "},\n  url       = {" + ZENODO_URL + "}\n}",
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
            el("p", { textContent: fmt(tA.curated_papers_total) + " peer-reviewed Versions of Record across a contiguous modern window (2018–2026, zero empty years) carrying " + fmt(tA.total_verified_claims) + " atomic experimental claims extracted strictly from Results, figures, and tables." }),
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
            el("p", { textContent: "Read-only RefSeq pangenome repertoire spanning " + fmt(aS.genomes.total_assemblies_harvested) + " assemblies and " + fmt(aS.effectors.t3ss_backed_protein_ids) + " T3SS-backed effectors across " + fmt(aS.effectors.mmseqs_90_clusters) + " MMseqs2 90% clusters and " + fmt(aS.structural_annotations.foldseek_tm05_clusters) + " Foldseek structural clusters." }),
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
      ["T3Epreprints active (JSON)", "../t3epreprints/data/t3epreprints_active.json"],
      ["T3Epreprints published archive (JSON)", "../t3epreprints/data/t3epreprints_archive.json"],
      ["T3Epreprints exclusion audit (JSON)", "../t3epreprints/data/t3epreprints_excluded.json"],
      ["RefT3Effectors catalog (JSON)", "../reft3effectors/data/reft3effectors.json"],
      ["RefT3Effectors protein sequences (FASTA)", "../reft3effectors/data/reft3effectors.fasta"],
      ["AllT3Effectors T3SS-backed catalog (TSV.GZ)", "../allt3effectors/data/allt3effectors_t3ss_backed.tsv.gz"],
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
    else if (state.pillar === "about") renderAbout();
    else if (state.pillar === "citations") renderCitations();
    else if (state.pillar === "team") renderTeam();
  }

  initHeaderKPIs();
  const h = (window.location.hash || "").slice(1);
  if (["t3epedia", "t3epreprints", "reft3effectors", "allt3effectors", "about", "citations", "team"].includes(h)) {
    switchPillar(h);
  } else {
    render();
  }
})();
