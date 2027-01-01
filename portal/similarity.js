/* Client-side protein sequence similarity search for OpenT3Effectors.
 *
 * Stage 1: Exact 4-mer + Murphy-10 reduced-alphabet 5-mer seeding across
 *          12,590 T3SS-backed MMseqs2 90% cluster reps (covering all 55,435
 *          AllT3Effectors) in ~260 KB of L2-cacheable query flags.
 * Stage 2: BLOSUM62 affine-gap Smith-Waterman local alignment (gap open -11,
 *          gap extend -1) across ALL 186 RefT3Effectors reviewed sequences
 *          plus top seeded AllT3Effectors cluster candidates.
 *
 * 100% static JS — works over HTTPS (GitHub Pages) and offline file://.
 */
(function () {
  "use strict";

  const AA_ORDER = "ARNDCQEGHILKMFPSTWYVBZX*";
  const AA_MAP = new Int16Array(128).fill(22); // default X
  for (let i = 0; i < AA_ORDER.length; i++) {
    const ch = AA_ORDER.charCodeAt(i);
    AA_MAP[ch] = i;
    if (ch >= 65 && ch <= 90) AA_MAP[ch + 32] = i;
  }

  // Standard NCBI BLOSUM62 matrix (24x24: ARNDCQEGHILKMFPSTWYVBZX*)
  const B62_ROWS = [
    [ 4,-1,-2,-2, 0,-1,-1, 0,-2,-1,-1,-1,-1,-2,-1, 1, 0,-3,-2, 0,-2,-1, 0,-4],
    [-1, 5, 0,-2,-3, 1, 0,-2, 0,-3,-2, 2,-1,-3,-2,-1,-1,-3,-2,-3,-1, 0,-1,-4],
    [-2, 0, 6, 1,-3, 0, 0, 0, 1,-3,-3, 0,-2,-3,-2, 1, 0,-4,-2,-3, 3, 0,-1,-4],
    [-2,-2, 1, 6,-3, 0, 2,-1,-1,-3,-4,-1,-3,-3,-1, 0,-1,-4,-3,-3, 4, 1,-1,-4],
    [ 0,-3,-3,-3, 9,-3,-4,-3,-3,-1,-1,-3,-1,-2,-3,-1,-1,-2,-2,-1,-3,-3,-2,-4],
    [-1, 1, 0, 0,-3, 5, 2,-2, 0,-3,-2, 1, 0,-3,-1, 0,-1,-2,-1,-2, 0, 3,-1,-4],
    [-1, 0, 0, 2,-4, 2, 5,-2, 0,-3,-3, 1,-2,-3,-1, 0,-1,-3,-2,-2, 1, 4,-1,-4],
    [ 0,-2, 0,-1,-3,-2,-2, 6,-2,-4,-4,-2,-3,-3,-2, 0,-2,-2,-3,-3,-1,-2,-1,-4],
    [-2, 0, 1,-1,-3, 0, 0,-2, 8,-3,-3,-1,-2,-1,-2,-1,-2,-2, 2,-3, 0, 0,-1,-4],
    [-1,-3,-3,-3,-1,-3,-3,-4,-3, 4, 2,-3, 1, 0,-3,-2,-1,-3,-1, 3,-3,-3,-1,-4],
    [-1,-2,-3,-4,-1,-2,-3,-4,-3, 2, 4,-2, 2, 0,-3,-2,-1,-2,-1, 1,-4,-3,-1,-4],
    [-1, 2, 0,-1,-3, 1, 1,-2,-1,-3,-2, 5,-1,-3,-1, 0,-1,-3,-2,-2, 0, 1,-1,-4],
    [-1,-1,-2,-3,-1, 0,-2,-3,-2, 1, 2,-1, 5, 0,-2,-1,-1,-1,-1, 1,-3,-1,-1,-4],
    [-2,-3,-3,-3,-2,-3,-3,-3,-1, 0, 0,-3, 0, 6,-4,-2,-2, 1, 3,-1,-3,-3,-1,-4],
    [-1,-2,-2,-1,-3,-1,-1,-2,-2,-3,-3,-1,-2,-4, 7,-1,-1,-4,-3,-2,-2,-1,-2,-4],
    [ 1,-1, 1, 0,-1, 0, 0, 0,-1,-2,-2, 0,-1,-2,-1, 4, 1,-3,-2,-2, 0, 0, 0,-4],
    [ 0,-1, 0,-1,-1,-1,-1,-2,-2,-1,-1,-1,-1,-2,-1, 1, 5,-2,-2, 0,-1,-1, 0,-4],
    [-3,-3,-4,-4,-2,-2,-3,-2,-2,-3,-2,-3,-1, 1,-4,-3,-2,11, 2,-3,-4,-3,-2,-4],
    [-2,-2,-2,-3,-2,-1,-2,-3, 2,-1,-1,-2,-1, 3,-3,-2,-2, 2, 7,-1,-3,-2,-1,-4],
    [ 0,-3,-3,-3,-1,-2,-2,-3,-3, 3, 1,-2, 1,-1,-2,-2, 0,-3,-1, 4,-3,-2,-1,-4],
    [-2,-1, 3, 4,-3, 0, 1,-1, 0,-3,-4, 0,-3,-3,-2, 0,-1,-4,-3,-3, 4, 1,-1,-4],
    [-1, 0, 0, 1,-3, 3, 4,-2, 0,-3,-3, 1,-1,-3,-1, 0,-1,-3,-2,-2, 1, 4,-1,-4],
    [ 0,-1,-1,-1,-2,-1,-1,-1,-1,-1,-1,-1,-1,-1,-2, 0, 0,-2,-1,-1,-1,-1,-1,-4],
    [-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4,-4, 1],
  ];
  const B62 = new Int8Array(24 * 24);
  for (let i = 0; i < 24; i++) {
    for (let j = 0; j < 24; j++) B62[i * 24 + j] = B62_ROWS[i][j];
  }

  // Exact 20-AA alphabet map (0..19, -1 otherwise)
  const EXACT20 = new Int8Array(128).fill(-1);
  const STD20 = "ACDEFGHIKLMNPQRSTVWY";
  for (let i = 0; i < 20; i++) {
    EXACT20[STD20.charCodeAt(i)] = i;
    EXACT20[STD20.charCodeAt(i) + 32] = i;
  }

  // Murphy-10 reduced alphabet (0..9, -1 otherwise) for remote homology seeding
  const M10 = new Int8Array(128).fill(-1);
  const M10_GROUPS = ["LVIM", "FYW", "AST", "P", "G", "C", "ED", "NQ", "KR", "H"];
  for (let g = 0; g < M10_GROUPS.length; g++) {
    for (let k = 0; k < M10_GROUPS[g].length; k++) {
      const ch = M10_GROUPS[g].charCodeAt(k);
      M10[ch] = g;
      M10[ch + 32] = g;
    }
  }

  const GAP_OPEN = 11;   // BLASTP convention: first gap residue costs -(open + extend) = -12
  const GAP_EXT = 1;
  const GAP_FIRST = GAP_OPEN + GAP_EXT;
  const LAMBDA = 0.267;
  const LN_K = Math.log(0.041);
  const LN_2 = Math.LN2;

  function parseFastaInput(raw) {
    const lines = String(raw || "").split(/\r?\n/);
    let header = "";
    const chunks = [];
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i].trim();
      if (!line) continue;
      if (line.startsWith(">")) {
        if (chunks.length > 0) break; // first sequence only
        header = line.slice(1).trim();
        continue;
      }
      chunks.push(line.replace(/[^A-Za-z*]/g, "").toUpperCase());
    }
    const seq = chunks.join("");
    let ntCount = 0;
    for (let i = 0; i < seq.length; i++) {
      const c = seq.charCodeAt(i);
      if (c === 65 || c === 67 || c === 71 || c === 84 || c === 85 || c === 78) ntCount++;
    }
    const looksLikeDna = seq.length >= 20 && ntCount / seq.length > 0.9;
    return { header, seq, looksLikeDna };
  }

  function encodeQuery(seq) {
    const out = new Uint8Array(seq.length);
    for (let i = 0; i < seq.length; i++) {
      const cc = seq.charCodeAt(i);
      out[i] = cc < 128 ? AA_MAP[cc] : 22;
    }
    return out;
  }

  function buildSeedFlags(qSeq) {
    const q4 = new Uint8Array(160000); // 20^4
    const q5 = new Uint8Array(100000); // 10^5
    let n4 = 0;
    let n5 = 0;
    for (let i = 0; i <= qSeq.length - 4; i++) {
      const a = qSeq.charCodeAt(i), b = qSeq.charCodeAt(i + 1), c = qSeq.charCodeAt(i + 2), d = qSeq.charCodeAt(i + 3);
      if (a < 128 && b < 128 && c < 128 && d < 128) {
        const ea = EXACT20[a], eb = EXACT20[b], ec = EXACT20[c], ed = EXACT20[d];
        if (ea >= 0 && eb >= 0 && ec >= 0 && ed >= 0) {
          const code = ((ea * 20 + eb) * 20 + ec) * 20 + ed;
          if (!q4[code]) { q4[code] = 1; n4++; }
        }
      }
      if (i <= qSeq.length - 5) {
        const e = qSeq.charCodeAt(i + 4);
        if (a < 128 && b < 128 && c < 128 && d < 128 && e < 128) {
          const ma = M10[a], mb = M10[b], mc = M10[c], md = M10[d], me = M10[e];
          if (ma >= 0 && mb >= 0 && mc >= 0 && md >= 0 && me >= 0) {
            const mcode = (((ma * 10 + mb) * 10 + mc) * 10 + md) * 10 + me;
            if (!q5[mcode]) { q5[mcode] = 1; n5++; }
          }
        }
      }
    }
    return { q4, q5, n4, n5 };
  }

  function scoreSeedsOnSeq(s, flags) {
    const q4 = flags.q4;
    const q5 = flags.q5;
    const len = s.length;
    let h4 = 0;
    let h5 = 0;
    // Fast rolling hash for exact 4-mer & Murphy-10 5-mer
    let eCode = 0, eRun = 0;
    let mCode = 0, mRun = 0;
    for (let i = 0; i < len; i++) {
      const cc = s.charCodeAt(i);
      if (cc < 128) {
        const ev = EXACT20[cc];
        if (ev >= 0) {
          eCode = (eCode % 8000) * 20 + ev;
          if (eRun < 4) eRun++;
          if (eRun === 4 && q4[eCode]) h4++;
        } else {
          eCode = 0; eRun = 0;
        }
        const mv = M10[cc];
        if (mv >= 0) {
          mCode = (mCode % 10000) * 10 + mv;
          if (mRun < 5) mRun++;
          if (mRun === 5 && q5[mCode]) h5++;
        } else {
          mCode = 0; mRun = 0;
        }
      } else {
        eCode = 0; eRun = 0; mCode = 0; mRun = 0;
      }
    }
    return { h4, h5, seedScore: h4 * 6 + h5 * 2 };
  }

  // Affine-gap Smith-Waterman local alignment with traceback
  function smithWaterman(qEnc, qStr, sStr, withTrace) {
    const m = qEnc.length;
    const n = sStr.length;
    if (m === 0 || n === 0) return null;

    const sEnc = encodeQuery(sStr);
    const Hprev = new Int32Array(n + 1);
    const Hcurr = new Int32Array(n + 1);
    const Fcol = new Int32Array(n + 1).fill(-1000000);
    // Trace bits per cell (only allocated when withTrace = true and m*n <= 4,000,000)
    const doTrace = withTrace && (m * n <= 4000000);
    const bt = doTrace ? new Uint8Array((m + 1) * (n + 1)) : null;

    let bestScore = 0;
    let bestI = 0;
    let bestJ = 0;

    for (let i = 1; i <= m; i++) {
      const qr = qEnc[i - 1] * 24;
      let E = -1000000;
      Hcurr[0] = 0;
      const rowOff = doTrace ? i * (n + 1) : 0;

      for (let j = 1; j <= n; j++) {
        const sub = B62[qr + sEnc[j - 1]];
        const diag = Hprev[j - 1] + sub;

        const eOpen = Hcurr[j - 1] - GAP_FIRST;
        const eExt = E - GAP_EXT;
        E = eOpen >= eExt ? eOpen : eExt;

        const fOpen = Hprev[j] - GAP_FIRST;
        const fExt = Fcol[j] - GAP_EXT;
        const F = fOpen >= fExt ? fOpen : fExt;
        Fcol[j] = F;

        let val = diag;
        let dir = 1; // 1=diag, 2=left(ins in query/gap in subj? Wait: j-1 means gap in query), 3=up(gap in subj)
        if (E > val) { val = E; dir = 2; }
        if (F > val) { val = F; dir = 3; }
        if (val <= 0) { val = 0; dir = 0; }

        Hcurr[j] = val;
        if (doTrace) {
          // Encode exact source for traceback (bits 0-1: H dir; bit 2: E opened from H; bit 3: F opened from H)
          let code = dir;
          if (eOpen >= eExt) code |= 4;
          if (fOpen >= fExt) code |= 8;
          bt[rowOff + j] = code;
        }
        if (val > bestScore) {
          bestScore = val;
          bestI = i;
          bestJ = j;
        }
      }
      // Swap Hprev/Hcurr
      Hprev.set(Hcurr);
    }

    if (bestScore <= 0) return null;

    const bits = (LAMBDA * bestScore - LN_K) / LN_2;
    if (!doTrace) {
      return { rawScore: bestScore, bits: Math.max(0, bits), qEnd: bestI, sEnd: bestJ, identity: null, positives: null, alnLen: null, qStart: null, sStart: null, qCov: null, sCov: null, alnText: "" };
    }

    // Traceback through Gotoh state machine
    let i = bestI;
    let j = bestJ;
    let state = 0; // 0=H, 1=E (gap in query), 2=F (gap in subj)
    const qAln = [];
    const mid = [];
    const sAln = [];
    let ident = 0;
    let pos = 0;
    let qStart = bestI;
    let sStart = bestJ;
    let safety = m + n + 5;

    while (i > 0 && j > 0 && safety-- > 0) {
      const code = bt[i * (n + 1) + j];
      if (state === 0) {
        const dir = code & 3;
        if (dir === 0) break;
        if (dir === 1) {
          const qc = qStr[i - 1];
          const sc = sStr[j - 1];
          qAln.push(qc);
          sAln.push(sc);
          const scVal = B62[qEnc[i - 1] * 24 + sEnc[j - 1]];
          if (qc === sc) { mid.push("|"); ident++; pos++; }
          else if (scVal > 0) { mid.push("+"); pos++; }
          else { mid.push(" "); }
          qStart = i;
          sStart = j;
          i--;
          j--;
        } else if (dir === 2) {
          state = 1;
        } else {
          state = 2;
        }
      } else if (state === 1) {
        // Horizontal move (j-1): gap in query
        qAln.push("-");
        mid.push(" ");
        sAln.push(sStr[j - 1]);
        sStart = j;
        const openedHere = (code & 4) !== 0;
        j--;
        if (openedHere) state = 0;
      } else {
        // Vertical move (i-1): gap in subject
        qAln.push(qStr[i - 1]);
        mid.push(" ");
        sAln.push("-");
        qStart = i;
        const openedHere = (code & 8) !== 0;
        i--;
        if (openedHere) state = 0;
      }
    }

    qAln.reverse();
    mid.reverse();
    sAln.reverse();
    const alnLen = qAln.length;
    const qSpan = bestI - qStart + 1;
    const sSpan = bestJ - sStart + 1;

    // Build 60-col formatted pairwise alignment
    const lines = [];
    let qPos = qStart;
    let sPos = sStart;
    const width = 60;
    for (let k = 0; k < alnLen; k += width) {
      const qChunk = qAln.slice(k, k + width).join("");
      const mChunk = mid.slice(k, k + width).join("");
      const sChunk = sAln.slice(k, k + width).join("");
      const qRes = qChunk.replace(/-/g, "").length;
      const sRes = sChunk.replace(/-/g, "").length;
      const qEndPos = qPos + qRes - (qRes > 0 ? 1 : 0);
      const sEndPos = sPos + sRes - (sRes > 0 ? 1 : 0);
      const ql = String(qPos).padStart(5, " ");
      const sl = String(sPos).padStart(5, " ");
      lines.push("Query " + ql + "  " + qChunk + "  " + qEndPos);
      lines.push("             " + mChunk);
      lines.push("Sbjct " + sl + "  " + sChunk + "  " + sEndPos);
      lines.push("");
      qPos += qRes;
      sPos += sRes;
    }

    return {
      rawScore: bestScore,
      bits: Math.max(0, bits),
      alnLen,
      ident,
      pos,
      identity: alnLen ? (ident * 100) / alnLen : 0,
      positives: alnLen ? (pos * 100) / alnLen : 0,
      qStart,
      qEnd: bestI,
      sStart,
      sEnd: bestJ,
      qCov: m ? (qSpan * 100) / m : 0,
      sCov: n ? (sSpan * 100) / n : 0,
      alnText: lines.join("\n").trimEnd(),
    };
  }

  function runSimilaritySearch(opts) {
    const t0 = performance.now();
    const parsed = parseFastaInput(opts.query);
    if (!parsed.seq || parsed.seq.length < 10) {
      return { error: "Please paste a protein amino acid sequence of at least 10 residues." };
    }
    if (parsed.looksLikeDna) {
      return { error: "Input looks like a nucleotide sequence (>90% A/C/G/T/U/N). Please paste a protein amino acid sequence." };
    }
    const qSeq = parsed.seq.length > 2500 ? parsed.seq.slice(0, 2500) : parsed.seq;
    const truncated = parsed.seq.length > 2500;
    const qEnc = encodeQuery(qSeq);
    const target = opts.target || "both";
    const maxHits = Math.min(50, Math.max(5, Number(opts.maxHits) || 25));
    const minBits = Number(opts.minBits) || 32;

    const hits = [];
    let screened = 0;
    let aligned = 0;

    // 1. RefT3Effectors (186 reviewed UniProt seqs — fast exact BLOSUM62 SW on all)
    if ((target === "both" || target === "ref") && Array.isArray(opts.refItems)) {
      const refWithSeq = opts.refItems.filter((x) => x.aa_sequence && x.aa_sequence.length >= 10);
      screened += refWithSeq.length;
      const scoredRef = [];
      for (let i = 0; i < refWithSeq.length; i++) {
        const it = refWithSeq[i];
        const res = smithWaterman(qEnc, qSeq, it.aa_sequence.toUpperCase(), false);
        aligned++;
        if (res && res.bits >= minBits) {
          scoredRef.push({ item: it, score: res });
        }
      }
      scoredRef.sort((a, b) => b.score.rawScore - a.score.rawScore);
      const topRef = scoredRef.slice(0, maxHits);
      for (let i = 0; i < topRef.length; i++) {
        const it = topRef[i].item;
        const full = smithWaterman(qEnc, qSeq, it.aa_sequence.toUpperCase(), true);
        if (!full) continue;
        hits.push({
          source: "RefT3Effectors",
          id: it.ref_id,
          name: it.effector_name,
          family: it.protein_full_name || it.effector_name,
          species: it.bacterial_species,
          host: it.interaction_mode,
          seqLen: it.aa_sequence.length,
          uniprotId: it.uniprot_id || "",
          afdb: false,
          clusterRep: it.pangenome_link ? it.pangenome_link.mmseqs_cluster_rep : "",
          clusterSize: it.pangenome_link ? it.pangenome_link.assembly_count : 0,
          t3ssMembers: 0,
          href: "index.html#reft3effectors/" + encodeURIComponent(it.ref_id),
          aln: full,
        });
      }
    }

    // 2. AllT3Effectors (12,590 T3SS-backed MMseqs2 90% cluster reps -> 55,435 effectors)
    if ((target === "both" || target === "all") && opts.simDb && Array.isArray(opts.simDb.rows)) {
      const db = opts.simDb;
      const flags = buildSeedFlags(qSeq);
      const rows = db.rows;
      screened += rows.length;
      const cands = [];
      for (let i = 0; i < rows.length; i++) {
        const r = rows[i];
        const sc = scoreSeedsOnSeq(r[10], flags);
        if (sc.seedScore > 0) {
          cands.push({ row: r, seedScore: sc.seedScore, h4: sc.h4, h5: sc.h5 });
        }
      }
      cands.sort((a, b) => b.seedScore - a.seedScore);
      const swLimit = qSeq.length > 800 ? 40 : 80;
      const pool = cands.slice(0, swLimit);
      const scoredAll = [];
      for (let i = 0; i < pool.length; i++) {
        const r = pool[i].row;
        const res = smithWaterman(qEnc, qSeq, r[10], false);
        aligned++;
        if (res && res.bits >= minBits) {
          scoredAll.push({ row: r, score: res, h4: pool[i].h4, h5: pool[i].h5 });
        }
      }
      scoredAll.sort((a, b) => b.score.rawScore - a.score.rawScore);
      const topAll = scoredAll.slice(0, maxHits);
      for (let i = 0; i < topAll.length; i++) {
        const r = topAll[i].row;
        const full = smithWaterman(qEnc, qSeq, r[10], true);
        if (!full) continue;
        hits.push({
          source: "AllT3Effectors",
          id: r[0],
          name: r[4],
          family: db.families[r[5]],
          species: db.species[r[7]],
          host: db.hosts[r[6]],
          seqLen: r[10].length,
          uniprotId: r[8] || "",
          afdb: !!r[9],
          clusterRep: r[1],
          clusterSize: r[3],
          t3ssMembers: r[2],
          href: "effector.html?id=" + encodeURIComponent(r[0]),
          aln: full,
        });
      }
    }

    hits.sort((a, b) => b.aln.rawScore - a.aln.rawScore);
    return {
      queryHeader: parsed.header || "Query",
      queryLen: qSeq.length,
      truncated,
      elapsedMs: Math.round(performance.now() - t0),
      screened,
      aligned,
      hits: hits.slice(0, maxHits),
    };
  }

  window.OT3E_SIM = {
    parseFastaInput,
    runSimilaritySearch,
  };
})();
