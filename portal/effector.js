(function () {
  "use strict";

  const HOST_CLASS = {
    animal: "animal",
    plant: "plant",
    symbiont: "symbiont",
    other: "general",
    unclassified: "general",
  };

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

  function fnv1a256(str) {
    let h = 2166136261 >>> 0;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    return (h & 0xff).toString(16).padStart(2, "0");
  }

  function cleanTok(v, fallback) {
    const s = String(v || "").replace(/\s+/g, " ").trim();
    return s ? s.replace(/ /g, "_").replace(/\|/g, "/") : fallback;
  }

  function copyWithFeedback(btn, text, okLabel) {
    const orig = btn.textContent;
    const done = (msg) => {
      btn.textContent = msg;
      setTimeout(() => { btn.textContent = orig; }, 1600);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => done(okLabel), () => done("Select text below"));
    } else {
      done("Select text below");
    }
  }

  function downloadText(filename, content) {
    const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  const root = document.getElementById("effector-root");
  const params = new URLSearchParams(window.location.search);
  const rawId = (params.get("id") || window.location.hash.replace(/^#/, "") || "").trim();

  function showError(msg) {
    document.title = "Effector not found — OpenT3Effectors";
    root.replaceChildren(
      el("div", { className: "effector-breadcrumb" }, [
        el("a", { href: "index.html#allt3effectors", textContent: "← Back to AllT3Effectors" }),
      ]),
      el("div", { className: "empty-state", style: "margin-top:1.5rem" }, [
        el("h2", { style: "margin-bottom:0.5rem", textContent: "Effector record not found" }),
        el("p", { style: "margin-bottom:1rem", textContent: msg }),
        el("a", { className: "btn btn-primary btn-sm", href: "index.html#allt3effectors", textContent: "Browse all 55,435 effectors" }),
      ])
    );
  }

  if (!rawId) {
    showError("Missing ?id= parameter. Provide a RefSeq protein accession (for example, ?id=WP_001295646.1).");
    return;
  }

  const shardHex = fnv1a256(rawId);

  function renderRecord(rid, r) {
    document.title = r.n + " (" + rid + ") — AllT3Effectors / OpenT3Effectors";

    const breadcrumb = el("nav", { className: "effector-breadcrumb", "aria-label": "Breadcrumb" }, [
      el("a", { href: "index.html#allt3effectors", textContent: "← AllT3Effectors" }),
      el("span", { className: "bc-sep", textContent: "/" }),
      el("a", { href: "index.html#allt3effectors/family/" + encodeURIComponent(r.f), textContent: r.f }),
      el("span", { className: "bc-sep", textContent: "/" }),
      el("a", { href: "index.html#allt3effectors/genus/" + encodeURIComponent(r.g), textContent: r.g }),
      el("span", { className: "bc-sep", textContent: "/" }),
      el("span", { className: "mono", textContent: rid }),
    ]);

    const chips = [
      el("span", { className: "chip " + (HOST_CLASS[r.hc] || "general"), textContent: r.hc }),
      el("span", { className: "chip outline", textContent: r.ev }),
      r.nwp ? el("span", { className: "chip breakthrough", textContent: "Novel vs initial ref" }) : el("span", { className: "chip badge-yes", textContent: "In initial ref DB" }),
      r.rev ? el("span", { className: "chip badge-yes", textContent: "Swiss-Prot reviewed" }) : null,
      r.afdb ? el("span", { className: "chip outline", textContent: "AFDB" + (r.plddt !== undefined ? " pLDDT " + Number(r.plddt).toFixed(1) : "") }) : null,
      r.ref ? el("a", { className: "chip badge-yes chip-link", href: "index.html#reft3effectors/" + encodeURIComponent(r.ref), textContent: "RefT3Effectors: " + r.ref }) : null,
    ].filter(Boolean);

    const header = el("div", { className: "effector-page-header" }, [
      el("div", {}, [
        el("div", { className: "chip-row", style: "margin-bottom:0.65rem" }, chips),
        el("h1", { className: "effector-title", textContent: r.n }),
        el("div", { className: "effector-subtitle" }, [
          el("span", { className: "mono", textContent: rid }),
          r.desc ? el("span", { textContent: " — " + r.desc }) : null,
        ]),
      ]),
      el("div", { className: "panel-actions" }, [
        el("a", { className: "btn btn-primary btn-sm", href: "index.html#similarity/" + encodeURIComponent(rid), textContent: "Find similar" }),
        el("a", { className: "btn btn-sm", href: "https://www.ncbi.nlm.nih.gov/protein/" + encodeURIComponent(rid), target: "_blank", rel: "noopener noreferrer", textContent: "NCBI RefSeq" }),
        r.uid ? el("a", { className: "btn btn-sm", href: "https://www.uniprot.org/uniprotkb/" + encodeURIComponent(r.uid), target: "_blank", rel: "noopener noreferrer", textContent: "UniProt " + r.uid }) : null,
        r.afdb && r.uid ? el("a", { className: "btn btn-sm", href: r.afurl || ("https://alphafold.ebi.ac.uk/entry/" + encodeURIComponent(r.uid)), target: "_blank", rel: "noopener noreferrer", textContent: "AlphaFold DB" }) : null,
      ].filter(Boolean)),
    ]);

    const strip = el("div", { className: "stat-strip" }, [
      el("div", { className: "stat-item" }, [el("div", { className: "stat-num", textContent: fmt(r.len) + " aa" }), el("div", { className: "stat-lbl", textContent: "Sequence length" })]),
      el("div", { className: "stat-item" }, [el("div", { className: "stat-num", textContent: fmt(r.asmc) }), el("div", { className: "stat-lbl", textContent: "RefSeq assemblies" })]),
      el("div", { className: "stat-item" }, [el("div", { className: "stat-num", textContent: fmt(r.strc) }), el("div", { className: "stat-lbl", textContent: "Strains (" + fmt(r.pvc) + " pathovars/isolates)" })]),
      el("div", { className: "stat-item" }, [el("div", { className: "stat-num", textContent: fmt(r.cs) }), el("div", { className: "stat-lbl", textContent: "MMseqs2 90% cluster size" })]),
    ]);

    const pdbIds = r.pdb ? String(r.pdb).split(/[,;\s]+/).filter(Boolean) : [];
    const metaRows = [
      ["RefSeq protein", el("a", { className: "mono", href: "https://www.ncbi.nlm.nih.gov/protein/" + encodeURIComponent(rid), target: "_blank", rel: "noopener noreferrer", textContent: rid })],
      ["Family", el("a", { href: "index.html#allt3effectors/family/" + encodeURIComponent(r.f), textContent: r.f })],
      ["Representative species", el("span", { className: "cell-species", textContent: r.sp })],
      ["Representative genus", el("a", { className: "cell-species", href: "index.html#allt3effectors/genus/" + encodeURIComponent(r.g), textContent: r.g })],
      r.st ? ["Representative strain", el("span", { className: "mono", textContent: r.st })] : null,
      r.inf ? ["Infraspecific label", r.inf] : null,
      r.cl ? ["Bacterial clade", r.cl] : null,
      r.asm ? ["Representative assembly", el("a", { className: "mono", href: "https://www.ncbi.nlm.nih.gov/datasets/genome/" + encodeURIComponent(r.asm) + "/", target: "_blank", rel: "noopener noreferrer", textContent: r.asm })] : null,
      r.tax ? ["NCBI Taxonomy ID", el("a", { className: "mono", href: "https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id=" + encodeURIComponent(r.tax), target: "_blank", rel: "noopener noreferrer", textContent: String(r.tax) })] : null,
      ["MMseqs2 90% cluster", el("span", {}, [
        r.rep_ok
          ? el("a", { className: "mono", href: "effector.html?id=" + encodeURIComponent(r.rep), textContent: r.rep })
          : el("a", { className: "mono", href: "https://www.ncbi.nlm.nih.gov/protein/" + encodeURIComponent(r.rep), target: "_blank", rel: "noopener noreferrer", textContent: r.rep + " (NCBI, non-T3SS rep)" }),
        " (",
        el("a", { href: "index.html#allt3effectors/cluster/" + encodeURIComponent(r.rep), textContent: "view T3SS-backed cluster members" }),
        ", total n=" + fmt(r.cs) + ")",
      ])],
      r.mk ? ["T3SS markers detected", el("span", { className: "mono", textContent: r.mk })] : null,
      r.db ? ["Evidence source", r.db + (r.bs !== undefined ? " (best bitscore " + r.bs + ")" : "")] : null,
      r.meta ? ["Search hit details", el("span", { className: "mono cell-sub-wrap", textContent: r.meta })] : null,
      r.note ? ["Reference note", el("span", { className: "mono cell-sub-wrap", textContent: r.note })] : null,
      r.draft ? ["Assembly status", "Observed in draft assemblies only"] : null,
      r.uid ? ["UniProtKB", el("a", { className: "mono", href: "https://www.uniprot.org/uniprotkb/" + encodeURIComponent(r.uid), target: "_blank", rel: "noopener noreferrer", textContent: r.uid + (r.rev ? " (Swiss-Prot reviewed)" : "") })] : null,
      r.afdb && r.uid ? ["AlphaFold DB model", el("span", {}, [
        el("a", { href: r.afurl || ("https://alphafold.ebi.ac.uk/entry/" + encodeURIComponent(r.uid)), target: "_blank", rel: "noopener noreferrer", textContent: r.uid + (r.afver ? " (" + r.afver + ")" : "") }),
        r.plddt !== undefined ? ", global pLDDT " + Number(r.plddt).toFixed(2) : "",
      ])] : null,
      pdbIds.length ? ["Experimental PDB entries", el("div", { className: "chip-row" }, pdbIds.map((pid) => el("a", { className: "chip outline mono chip-link", href: "https://www.rcsb.org/structure/" + encodeURIComponent(pid), target: "_blank", rel: "noopener noreferrer", textContent: pid })))] : null,
      r.ref ? ["RefT3Effectors entry", el("a", { href: "index.html#reft3effectors/" + encodeURIComponent(r.ref), textContent: r.ref + " (open validated record)" })] : null,
      ["SHA-256 sequence hash", el("span", { className: "mono cell-sub-wrap", textContent: r.h })],
    ].filter(Boolean);

    const metaSection = el("section", { className: "prose-section" }, [
      el("h3", { textContent: "Record metadata & cross-links" }),
      el("dl", { className: "meta-dl effector-dl" }, metaRows.flatMap(([k, v]) => [el("dt", { textContent: k }), el("dd", {}, v)])),
    ]);

    const distItems = [];
    if (r.gs) distItems.push(el("div", {}, [el("div", { className: "section-heading", textContent: "Sample genera" }), el("p", { className: "claim-text", textContent: String(r.gs).replace(/;/g, ", ") })]));
    if (r.sps) distItems.push(el("div", {}, [el("div", { className: "section-heading", textContent: "Sample species" }), el("p", { className: "claim-text cell-species", textContent: String(r.sps).replace(/;/g, ", ") })]));
    if (r.asms) distItems.push(el("div", {}, [el("div", { className: "section-heading", textContent: "Sample RefSeq assemblies" }), el("p", { className: "mono cell-sub-wrap", textContent: String(r.asms).replace(/;/g, ", ") })]));

    const distSection = distItems.length
      ? el("section", { className: "prose-section" }, [el("h3", { textContent: "Taxonomic & assembly distribution" }), ...distItems])
      : null;

    let suSection = null;
    if (Array.isArray(r.su) && r.su.length) {
      suSection = el("section", { className: "prose-section" }, [
        el("h3", { textContent: "AlphaFold DB structural domain units (" + r.su.length + ")" }),
        el("div", { className: "table-wrap" }, el("table", {}, [
          el("thead", {}, el("tr", {}, ["Domain ID", "Region", "Len", "pLDDT", "Foldseek cluster", "PDB match / novelty"].map((h) => el("th", { textContent: h })))),
          el("tbody", {}, r.su.map((u) => el("tr", {}, [
            el("td", { className: "mono", textContent: u[0] }),
            el("td", { className: "tabular", textContent: u[1] + "–" + u[2] }),
            el("td", { className: "cell-num", textContent: fmt(u[3]) + " aa" }),
            el("td", { className: "cell-num", textContent: u[4] !== null ? Number(u[4]).toFixed(1) : "—" }),
            el("td", {}, [el("div", { className: "mono", textContent: u[5] }), el("div", { className: "cell-sub", textContent: "n=" + fmt(u[6]) })]),
            el("td", {}, el("div", { className: "chip-row" }, [
              u[7] ? el("span", { className: "chip breakthrough", textContent: "Novel vs PDB" }) : el("span", { className: "chip outline mono", textContent: (u[8] || "PDB") + (u[9] !== null ? " TM " + Number(u[9]).toFixed(2) : "") }),
              u[10] ? el("div", { className: "cell-sub", style: "width:100%", textContent: u[10] }) : null,
            ])),
          ]))),
        ])),
      ]);
    }

    const metaTokens = [
      cleanTok(r.n, "unnamed"),
      cleanTok(r.hc, "unclassified"),
      cleanTok(r.sp, "unknown_species"),
      "family=" + cleanTok(r.f, "Unassigned"),
      "len=" + r.len,
      "assemblies=" + r.asmc,
      "mmseqs90=" + cleanTok(r.rep, rid),
    ];
    if (r.uid) metaTokens.push("uniprot=" + cleanTok(r.uid));
    const wrapped = r.seq.match(/.{1,60}/g).join("\n");
    const fasta = ">" + rid + " " + metaTokens.join("|") + "\n" + wrapped + "\n";

    const copyBtn = el("button", { className: "btn btn-primary btn-sm", type: "button", textContent: "Copy FASTA" });
    copyBtn.addEventListener("click", () => copyWithFeedback(copyBtn, fasta, "Copied FASTA"));
    const dlBtn = el("button", { className: "btn btn-sm", type: "button", textContent: "Download .faa" });
    dlBtn.addEventListener("click", () => downloadText(rid + ".faa", fasta));

    const seqSection = el("section", { className: "prose-section" }, [
      el("div", { className: "seq-head-row" }, [
        el("h3", { style: "margin:0", textContent: "Protein sequence (" + fmt(r.len) + " aa)" }),
        el("div", { className: "panel-actions" }, [copyBtn, dlBtn]),
      ]),
      el("pre", { className: "seq-box effector-seq-box", textContent: fasta }),
    ]);

    root.replaceChildren(
      breadcrumb,
      header,
      strip,
      el("div", { className: "prose-stack", style: "margin-top:1.75rem" }, [seqSection, metaSection, suSection, distSection].filter(Boolean))
    );
  }

  function loadShard() {
    window.OT3E_SHARDS = window.OT3E_SHARDS || {};
    if (window.OT3E_SHARDS[shardHex]) {
      const rec = window.OT3E_SHARDS[shardHex][rawId];
      if (rec) renderRecord(rawId, rec);
      else showError("Accession " + rawId + " was not found in the 55,435 T3SS-backed AllT3Effectors catalog.");
      return;
    }
    const sc = document.createElement("script");
    sc.src = "data/effectors/s_" + shardHex + ".js";
    sc.onload = () => {
      const bucket = window.OT3E_SHARDS && window.OT3E_SHARDS[shardHex];
      const rec = bucket && bucket[rawId];
      if (rec) renderRecord(rawId, rec);
      else showError("Accession " + rawId + " was not found in the 55,435 T3SS-backed AllT3Effectors catalog.");
    };
    sc.onerror = () => {
      showError("Could not load data shard s_" + shardHex + ".js for " + rawId + ".");
    };
    document.head.appendChild(sc);
  }

  loadShard();
})();
