/* Client-side protein sequence similarity search for OpenT3Effectors.
 *
 * Stage 1: Repeat-safe unique exact 4-mer + Murphy-10 reduced-alphabet 5-mer
 *          seeding across 12,590 T3SS-backed MMseqs2 90% cluster reps
 *          (covering all 55,435 AllT3Effectors).
 * Stage 2: BLOSUM62 affine-gap Smith-Waterman local alignment (gap open -11,
 *          gap extend -1), using diagonal-banded SW for large pairs (m*n > 400k)
 *          and non-blocking chunked execution with progress callbacks.
 *
 * 100% static JS — works over HTTPS (GitHub Pages) and offline file://.
 */
(function () {
  "use strict";

  const AA_ORDER = "ARNDCQEGHILKMFPSTWYVBZX*";
  const AA_MAP = new Int16Array(128).fill(22);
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

  const EXACT20 = new Int8Array(128).fill(-1);
  const STD20 = "ACDEFGHIKLMNPQRSTVWY";
  for (let i = 0; i < 20; i++) {
    EXACT20[STD20.charCodeAt(i)] = i;
    EXACT20[STD20.charCodeAt(i) + 32] = i;
  }

  const M10 = new Int8Array(128).fill(-1);
  const M10_GROUPS = ["LVIM", "FYW", "AST", "P", "G", "C", "ED", "NQ", "KR", "H"];
  for (let g = 0; g < M10_GROUPS.length; g++) {
    for (let k = 0; k < M10_GROUPS[g].length; k++) {
      const ch = M10_GROUPS[g].charCodeAt(k);
      M10[ch] = g;
      M10[ch + 32] = g;
    }
  }

  const GAP_OPEN = 11;
  const GAP_EXT = 1;
  const GAP_FIRST = GAP_OPEN + GAP_EXT;
  const LAMBDA = 0.267;
  const LN_K = Math.log(0.041);
  const LN_2 = Math.LN2;
  const FULL_SW_CELL_LIMIT = 400000;
  const BAND_HALF = 160;
  const DIAG_BIN = 32;

  function parseFastaInput(raw) {
    const lines = String(raw || "").split(/\r?\n/);
    let header = "";
    const chunks = [];
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i].trim();
      if (!line) continue;
      if (line.startsWith(">")) {
        if (chunks.length > 0) break;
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

  // Stores unique query 4-mer & M10 5-mer flags + first/sample positions for diagonal finding
  function buildSeedIndex(qSeq) {
    const q4 = new Uint8Array(160000);
    const q5 = new Uint8Array(100000);
    const q4Pos = new Int32Array(160000).fill(-1);
    const q5Pos = new Int32Array(100000).fill(-1);
    const stamp4 = new Uint32Array(160000);
    const stamp5 = new Uint32Array(100000);
    let stamp = 0;
    let n4 = 0;
    let n5 = 0;
    for (let i = 0; i <= qSeq.length - 4; i++) {
      const a = qSeq.charCodeAt(i), b = qSeq.charCodeAt(i + 1), c = qSeq.charCodeAt(i + 2), d = qSeq.charCodeAt(i + 3);
      if (a < 128 && b < 128 && c < 128 && d < 128) {
        const ea = EXACT20[a], eb = EXACT20[b], ec = EXACT20[c], ed = EXACT20[d];
        if (ea >= 0 && eb >= 0 && ec >= 0 && ed >= 0) {
          const code = ((ea * 20 + eb) * 20 + ec) * 20 + ed;
          if (!q4[code]) { q4[code] = 1; q4Pos[code] = i; n4++; }
          else if (q4Pos[code] >= 0) { q4Pos[code] = -2; } // repetitive in query -> don't bias diag
        }
      }
      if (i <= qSeq.length - 5) {
        const e = qSeq.charCodeAt(i + 4);
        if (a < 128 && b < 128 && c < 128 && d < 128 && e < 128) {
          const ma = M10[a], mb = M10[b], mc = M10[c], md = M10[d], me = M10[e];
          if (ma >= 0 && mb >= 0 && mc >= 0 && md >= 0 && me >= 0) {
            const mcode = (((ma * 10 + mb) * 10 + mc) * 10 + md) * 10 + me;
            if (!q5[mcode]) { q5[mcode] = 1; q5Pos[mcode] = i; n5++; }
            else if (q5Pos[mcode] >= 0) { q5Pos[mcode] = -2; }
          }
        }
      }
    }
    return { q4, q5, q4Pos, q5Pos, stamp4, stamp5, nextStamp: () => (++stamp), n4, n5 };
  }

  // Repeat-safe unique k-mer hit scoring (zero per-sequence heap allocation)
  function scoreSeedsOnSeq(s, idx, qLen) {
    const q4 = idx.q4, q5 = idx.q5;
    const st4 = idx.stamp4, st5 = idx.stamp5;
    const mark = idx.nextStamp();
    const len = s.length;
    let h4 = 0, h5 = 0;
    let eCode = 0, eRun = 0;
    let mCode = 0, mRun = 0;
    for (let i = 0; i < len; i++) {
      const cc = s.charCodeAt(i);
      if (cc < 128) {
        const ev = EXACT20[cc];
        if (ev >= 0) {
          eCode = (eCode % 8000) * 20 + ev;
          if (eRun < 4) eRun++;
          if (eRun === 4 && q4[eCode] && st4[eCode] !== mark) {
            st4[eCode] = mark;
            h4++;
          }
        } else {
          eCode = 0; eRun = 0;
        }
        const mv = M10[cc];
        if (mv >= 0) {
          mCode = (mCode % 10000) * 10 + mv;
          if (mRun < 5) mRun++;
          if (mRun === 5 && q5[mCode] && st5[mCode] !== mark) {
            st5[mCode] = mark;
            h5++;
          }
        } else {
          mCode = 0; mRun = 0;
        }
      } else {
        eCode = 0; eRun = 0; mCode = 0; mRun = 0;
      }
    }
    const raw = h4 * 6 + h5 * 2;
    if (raw === 0) return { h4: 0, h5: 0, seedScore: 0 };
    // Only dampen subjects much longer than the query so full-length homologs outrank truncated fragments
    const refLen = Math.max(300, (qLen || 300) * 1.15);
    const norm = len > refLen ? Math.sqrt(len / refLen) : 1.0;
    return { h4, h5, seedScore: raw / norm };
  }

  // Locate strongest diagonal d = j - i from non-repetitive matching k-mers
  function findBestDiagonal(qLen, s, idx) {
    const q4Pos = idx.q4Pos, q5Pos = idx.q5Pos;
    const sLen = s.length;
    const nBins = Math.ceil((qLen + sLen + DIAG_BIN) / DIAG_BIN) + 2;
    const hist = new Int32Array(nBins);
    let eCode = 0, eRun = 0;
    let mCode = 0, mRun = 0;
    for (let j = 0; j < sLen; j++) {
      const cc = s.charCodeAt(j);
      if (cc < 128) {
        const ev = EXACT20[cc];
        if (ev >= 0) {
          eCode = (eCode % 8000) * 20 + ev;
          if (eRun < 4) eRun++;
          if (eRun === 4) {
            const qi = q4Pos[eCode];
            if (qi >= 0) {
              const b = ((j - 3 - qi + qLen) / DIAG_BIN) | 0;
              if (b >= 0 && b < nBins) hist[b] += 4;
            }
          }
        } else { eCode = 0; eRun = 0; }
        const mv = M10[cc];
        if (mv >= 0) {
          mCode = (mCode % 10000) * 10 + mv;
          if (mRun < 5) mRun++;
          if (mRun === 5) {
            const qi = q5Pos[mCode];
            if (qi >= 0) {
              const b = ((j - 4 - qi + qLen) / DIAG_BIN) | 0;
              if (b >= 0 && b < nBins) hist[b] += 1;
            }
          }
        } else { mCode = 0; mRun = 0; }
      } else { eCode = 0; eRun = 0; mCode = 0; mRun = 0; }
    }
    let bestBin = -1, bestVal = 0;
    for (let b = 0; b < nBins; b++) {
      const v = hist[b] + (b > 0 ? hist[b - 1] >> 1 : 0) + (b + 1 < nBins ? hist[b + 1] >> 1 : 0);
      if (v > bestVal) { bestVal = v; bestBin = b; }
    }
    if (bestBin < 0 || bestVal === 0) return 0;
    return bestBin * DIAG_BIN + (DIAG_BIN >> 1) - qLen;
  }

  function formatAlignment(qAln, mid, sAln, qStart, sStart) {
    const alnLen = qAln.length;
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
      lines.push("Query " + String(qPos).padStart(5, " ") + "  " + qChunk + "  " + qEndPos);
      lines.push("             " + mChunk);
      lines.push("Sbjct " + String(sPos).padStart(5, " ") + "  " + sChunk + "  " + sEndPos);
      lines.push("");
      qPos += qRes;
      sPos += sRes;
    }
    return lines.join("\n").trimEnd();
  }

  // Banded or full affine-gap Smith-Waterman local alignment
  function smithWaterman(qEnc, qStr, sStr, opts) {
    const withTrace = !!(opts && opts.withTrace);
    const seedIdx = opts && opts.seedIdx;
    const m = qEnc.length;
    const n = sStr.length;
    if (m === 0 || n === 0) return null;

    const useBand = (m * n > FULL_SW_CELL_LIMIT) && !!seedIdx;
    let diag = 0;
    let iMin = 1, iMax = m;
    let qOff = 0, sOff = 0;
    let qSub = qStr, sSub = sStr, qEncSub = qEnc;

    if (useBand) {
      diag = findBestDiagonal(m, sStr, seedIdx);
      // Extract local diagonal corridor ±(BAND_HALF + margin) capped cleanly to prevent runaway VRAM
      const qStartWin = Math.max(0, -diag - BAND_HALF);
      const qEndWin = Math.min(m, n - diag + BAND_HALF);
      const winLen = qEndWin - qStartWin;
      if (winLen >= 10) {
        iMin = 1;
        iMax = winLen;
        qOff = qStartWin;
        const sStartWin = Math.max(0, qStartWin + diag - BAND_HALF);
        const sEndWin = Math.min(n, qEndWin + diag + BAND_HALF);
        sOff = sStartWin;
        qSub = qStr.slice(qStartWin, qEndWin);
        qEncSub = qEnc.subarray(qStartWin, qEndWin);
        sSub = sStr.slice(sStartWin, sEndWin);
      }
    }

    const mm = qEncSub.length;
    const nn = sSub.length;
    if (mm === 0 || nn === 0) return null;

    const sEnc = encodeQuery(sSub);
    const Hprev = new Int32Array(nn + 1);
    const Hcurr = new Int32Array(nn + 1);
    const Fcol = new Int32Array(nn + 1).fill(-1000000);

    // Restrict column loop to the diagonal band when useBand is true
    const bandShift = (qOff - sOff) + diag;
    const bandW = useBand ? BAND_HALF : nn;
    const estCells = useBand ? mm * Math.min(nn, bandW * 2 + 1) : mm * nn;
    const doTrace = withTrace && (mm * nn <= 4500000 || (useBand && estCells <= 4500000));
    // Compact row-banded traceback when banded
    const bandStride = useBand ? (bandW * 2 + 3) : (nn + 1);
    const bt = doTrace ? new Uint8Array((mm + 1) * bandStride) : null;

    let bestScore = 0;
    let bestI = 0;
    let bestJ = 0;

    for (let i = iMin; i <= iMax; i++) {
      const qr = qEncSub[i - 1] * 24;
      let E = -1000000;
      let jLo = 1, jHi = nn;
      if (useBand) {
        const center = i + bandShift;
        jLo = Math.max(1, center - bandW);
        jHi = Math.min(nn, center + bandW);
        if (jLo > jHi) { Hprev.fill(0); continue; }
        Hcurr[jLo - 1] = 0;
        if (jHi < nn) Hprev[jHi + 1] = 0;
      } else {
        Hcurr[0] = 0;
      }
      const rowOff = doTrace ? i * bandStride : 0;

      for (let j = jLo; j <= jHi; j++) {
        const sub = B62[qr + sEnc[j - 1]];
        const diagScore = Hprev[j - 1] + sub;

        const eOpen = Hcurr[j - 1] - GAP_FIRST;
        const eExt = E - GAP_EXT;
        E = eOpen >= eExt ? eOpen : eExt;

        const fOpen = Hprev[j] - GAP_FIRST;
        const fExt = Fcol[j] - GAP_EXT;
        const F = fOpen >= fExt ? fOpen : fExt;
        Fcol[j] = F;

        let val = diagScore;
        let dir = 1;
        if (E > val) { val = E; dir = 2; }
        if (F > val) { val = F; dir = 3; }
        if (val <= 0) { val = 0; dir = 0; }

        Hcurr[j] = val;
        if (doTrace) {
          let code = dir;
          if (eOpen >= eExt) code |= 4;
          if (fOpen >= fExt) code |= 8;
          const bCol = useBand ? (j - (i + bandShift) + bandW + 1) : j;
          if (bCol >= 0 && bCol < bandStride) bt[rowOff + bCol] = code;
        }
        if (val > bestScore) {
          bestScore = val;
          bestI = i;
          bestJ = j;
        }
      }
      if (useBand) {
        // Clear stale edge cells just outside band for next row
        for (let j = jLo; j <= jHi; j++) Hprev[j] = Hcurr[j];
        if (jLo > 1) Hprev[jLo - 1] = 0;
      } else {
        Hprev.set(Hcurr);
      }
    }

    if (bestScore <= 0) return null;
    const bits = Math.max(0, (LAMBDA * bestScore - LN_K) / LN_2);

    if (!doTrace) {
      return {
        rawScore: bestScore,
        bits,
        banded: useBand,
        alnLen: null,
        ident: null,
        pos: null,
        identity: null,
        positives: null,
        qStart: null,
        qEnd: bestI + qOff,
        sStart: null,
        sEnd: bestJ + sOff,
        qCov: null,
        sCov: null,
        alnText: "",
      };
    }

    let i = bestI, j = bestJ, state = 0;
    const qAln = [], mid = [], sAln = [];
    let ident = 0, pos = 0;
    let qStart = bestI, sStart = bestJ;
    let safety = mm + nn + 10;

    while (i > 0 && j > 0 && safety-- > 0) {
      const bCol = useBand ? (j - (i + bandShift) + bandW + 1) : j;
      if (bCol < 0 || bCol >= bandStride) break;
      const code = bt[i * bandStride + bCol];
      if (state === 0) {
        const dir = code & 3;
        if (dir === 0) break;
        if (dir === 1) {
          const qc = qSub[i - 1], sc = sSub[j - 1];
          qAln.push(qc); sAln.push(sc);
          const sv = B62[qEncSub[i - 1] * 24 + sEnc[j - 1]];
          if (qc === sc) { mid.push("|"); ident++; pos++; }
          else if (sv > 0) { mid.push("+"); pos++; }
          else { mid.push(" "); }
          qStart = i; sStart = j;
          i--; j--;
        } else if (dir === 2) { state = 1; }
        else { state = 2; }
      } else if (state === 1) {
        qAln.push("-"); mid.push(" "); sAln.push(sSub[j - 1]);
        sStart = j;
        const openedHere = (code & 4) !== 0;
        j--;
        if (openedHere) state = 0;
      } else {
        qAln.push(qSub[i - 1]); mid.push(" "); sAln.push("-");
        qStart = i;
        const openedHere = (code & 8) !== 0;
        i--;
        if (openedHere) state = 0;
      }
    }

    qAln.reverse(); mid.reverse(); sAln.reverse();
    const alnLen = qAln.length;
    const gqStart = qStart + qOff, gqEnd = bestI + qOff;
    const gsStart = sStart + sOff, gsEnd = bestJ + sOff;

    return {
      rawScore: bestScore,
      bits,
      banded: useBand,
      alnLen,
      ident,
      pos,
      identity: alnLen ? (ident * 100) / alnLen : 0,
      positives: alnLen ? (pos * 100) / alnLen : 0,
      qStart: gqStart,
      qEnd: gqEnd,
      sStart: gsStart,
      sEnd: gsEnd,
      qCov: m ? ((gqEnd - gqStart + 1) * 100) / m : 0,
      sCov: n ? ((gsEnd - gsStart + 1) * 100) / n : 0,
      alnText: formatAlignment(qAln, mid, sAln, gqStart, gsStart),
    };
  }

  function alignPair(queryStr, subjStr) {
    const parsed = parseFastaInput(queryStr);
    const qSeq = parsed.seq.length > 2500 ? parsed.seq.slice(0, 2500) : parsed.seq;
    const qEnc = encodeQuery(qSeq);
    const seedIdx = buildSeedIndex(qSeq);
    return smithWaterman(qEnc, qSeq, subjStr.toUpperCase(), { withTrace: true, seedIdx });
  }

  // Non-blocking chunked similarity search with progress callbacks & cancellation
  function runSimilaritySearchAsync(opts) {
    const t0 = performance.now();
    const onProgress = typeof opts.onProgress === "function" ? opts.onProgress : () => {};
    const onDone = typeof opts.onDone === "function" ? opts.onDone : () => {};
    const isCancelled = typeof opts.isCancelled === "function" ? opts.isCancelled : () => false;

    const parsed = parseFastaInput(opts.query);
    if (!parsed.seq || parsed.seq.length < 10) {
      onDone({ error: "Please paste a protein amino acid sequence of at least 10 residues." });
      return;
    }
    if (parsed.looksLikeDna) {
      onDone({ error: "Input looks like a nucleotide sequence (>90% A/C/G/T/U/N). Please paste a protein amino acid sequence." });
      return;
    }
    const qSeq = parsed.seq.length > 2500 ? parsed.seq.slice(0, 2500) : parsed.seq;
    const truncated = parsed.seq.length > 2500;
    const qEnc = encodeQuery(qSeq);
    const seedIdx = buildSeedIndex(qSeq);
    const target = opts.target || "both";
    const maxHits = Math.min(50, Math.max(5, Number(opts.maxHits) || 25));
    const minBits = Number(opts.minBits) || 32;
    const isLong = qSeq.length > 700;

    let screened = 0;
    let aligned = 0;
    const jobs = []; // { source, seq, meta }

    // Step 1: seed-screen RefT3Effectors (on long queries, keep top 40 seeded; on normal, keep all 186)
    const refPool = ((target === "both" || target === "ref") && Array.isArray(opts.refItems))
      ? opts.refItems.filter((x) => x.aa_sequence && x.aa_sequence.length >= 10)
      : [];

    const allRows = ((target === "both" || target === "all") && opts.simDb && Array.isArray(opts.simDb.rows))
      ? opts.simDb.rows
      : [];
    const db = opts.simDb || null;

    let allIdx = 0;
    const allCands = [];

    function screenRefAndStartAlign() {
      if (isCancelled()) return;
      if (refPool.length) {
        screened += refPool.length;
        let chosenRef = refPool;
        if (isLong) {
          const refScored = [];
          for (let i = 0; i < refPool.length; i++) {
            const it = refPool[i];
            const sc = scoreSeedsOnSeq(it.aa_sequence.toUpperCase(), seedIdx, qSeq.length);
            if (sc.seedScore > 0) refScored.push({ item: it, seedScore: sc.seedScore });
          }
          refScored.sort((a, b) => b.seedScore - a.seedScore);
          chosenRef = refScored.slice(0, 40).map((x) => x.item);
        }
        for (let i = 0; i < chosenRef.length; i++) {
          const it = chosenRef[i];
          jobs.push({
            source: "RefT3Effectors",
            seq: it.aa_sequence.toUpperCase(),
            meta: {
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
            },
          });
        }
      }

      if (allCands.length) {
        allCands.sort((a, b) => b.seedScore - a.seedScore);
        const swLimit = isLong ? 30 : 75;
        const pool = allCands.slice(0, swLimit);
        for (let i = 0; i < pool.length; i++) {
          const r = pool[i].row;
          jobs.push({
            source: "AllT3Effectors",
            seq: r[10],
            meta: {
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
            },
          });
        }
      }

      if (!jobs.length) {
        onDone({
          queryHeader: parsed.header || "Query",
          queryLen: qSeq.length,
          truncated,
          elapsedMs: Math.round(performance.now() - t0),
          screened,
          aligned: 0,
          hits: [],
        });
        return;
      }

      let ji = 0;
      const scored = [];
      function alignSlice() {
        if (isCancelled()) return;
        const sliceStart = performance.now();
        try {
          while (ji < jobs.length && (performance.now() - sliceStart) < 22) {
            const job = jobs[ji++];
            const res = smithWaterman(qEnc, qSeq, job.seq, { withTrace: false, seedIdx });
            aligned++;
            if (res && res.bits >= minBits) {
              scored.push({ job, res });
            }
          }
        } catch (err) {
          onDone({ error: "Alignment error: " + String(err && err.message ? err.message : err) });
          return;
        }
        if (ji < jobs.length) {
          onProgress("Aligning candidates (" + ji + " / " + jobs.length + ")…");
          setTimeout(alignSlice, 0);
          return;
        }

        // Split top hits per DB (up to maxHits each), compute full traceback for final hits (up to top 10 immediately, rest lazy!)
        const refHits = scored.filter((x) => x.job.source === "RefT3Effectors").sort((a, b) => b.res.rawScore - a.res.rawScore).slice(0, maxHits);
        const allHits = scored.filter((x) => x.job.source === "AllT3Effectors").sort((a, b) => b.res.rawScore - a.res.rawScore).slice(0, maxHits);
        const merged = refHits.concat(allHits).sort((a, b) => b.res.rawScore - a.res.rawScore).slice(0, maxHits);

        const finalHits = [];
        for (let i = 0; i < merged.length; i++) {
          const item = merged[i];
          let aln = item.res;
          if (i < 12) {
            const full = smithWaterman(qEnc, qSeq, item.job.seq, { withTrace: true, seedIdx });
            if (full) aln = full;
          }
          finalHits.push(Object.assign({}, item.job.meta, { aln, subjSeq: item.job.seq }));
        }

        onDone({
          queryHeader: parsed.header || "Query",
          queryLen: qSeq.length,
          truncated,
          elapsedMs: Math.round(performance.now() - t0),
          screened,
          aligned,
          hits: finalHits,
        });
      }

      onProgress("Aligning candidates (0 / " + jobs.length + ")…");
      setTimeout(alignSlice, 0);
    }

    function screenAllSlice() {
      if (isCancelled()) return;
      const sliceStart = performance.now();
      try {
        while (allIdx < allRows.length && (performance.now() - sliceStart) < 22) {
          const r = allRows[allIdx++];
          screened++;
          const sc = scoreSeedsOnSeq(r[10], seedIdx, qSeq.length);
          if (sc.seedScore > 0) allCands.push({ row: r, seedScore: sc.seedScore });
        }
      } catch (err) {
        onDone({ error: "Seed scan error: " + String(err && err.message ? err.message : err) });
        return;
      }
      if (allIdx < allRows.length) {
        onProgress("Screening " + allIdx.toLocaleString("en-US") + " / " + allRows.length.toLocaleString("en-US") + " clusters…");
        setTimeout(screenAllSlice, 0);
        return;
      }
      screenRefAndStartAlign();
    }

    if (allRows.length) {
      onProgress("Screening 0 / " + allRows.length.toLocaleString("en-US") + " clusters…");
      setTimeout(screenAllSlice, 0);
    } else {
      onProgress("Screening RefT3Effectors…");
      setTimeout(screenRefAndStartAlign, 0);
    }
  }

  function runSimilaritySearch(opts) {
    let out = null;
    // Legacy sync wrapper kept lightweight for small queries
    const parsed = parseFastaInput(opts.query);
    if (!parsed.seq || parsed.seq.length < 10) return { error: "Please paste a protein amino acid sequence of at least 10 residues." };
    if (parsed.looksLikeDna) return { error: "Input looks like a nucleotide sequence (>90% A/C/G/T/U/N)." };
    const qSeq = parsed.seq.length > 2500 ? parsed.seq.slice(0, 2500) : parsed.seq;
    const qEnc = encodeQuery(qSeq);
    const seedIdx = buildSeedIndex(qSeq);
    const target = opts.target || "both";
    const minBits = Number(opts.minBits) || 32;
    const maxHits = Math.min(50, Math.max(5, Number(opts.maxHits) || 25));
    const hits = [];
    if ((target === "both" || target === "ref") && Array.isArray(opts.refItems)) {
      for (const it of opts.refItems) {
        if (!it.aa_sequence) continue;
        const r = smithWaterman(qEnc, qSeq, it.aa_sequence.toUpperCase(), { withTrace: true, seedIdx });
        if (r && r.bits >= minBits) hits.push({ source: "RefT3Effectors", id: it.ref_id, name: it.effector_name, aln: r });
      }
    }
    hits.sort((a, b) => b.aln.rawScore - a.aln.rawScore);
    out = { queryHeader: parsed.header || "Query", queryLen: qSeq.length, hits: hits.slice(0, maxHits) };
    return out;
  }

  window.OT3E_SIM = {
    parseFastaInput,
    alignPair,
    runSimilaritySearch,
    runSimilaritySearchAsync,
  };
})();
