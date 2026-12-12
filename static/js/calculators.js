(function () {
    "use strict";

    function fmtINR(num) {
        if (!Number.isFinite(num)) return "-";
        return "₹" + Number(num).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }

    function fmtNum(num, digits = 2) {
        if (!Number.isFinite(num)) return "-";
        return Number(num).toLocaleString("en-IN", { minimumFractionDigits: digits, maximumFractionDigits: digits });
    }

    function showErr(el, msg) {
        if (!el) return;
        if (!msg) {
            el.textContent = "";
            el.classList.add("d-none");
        } else {
            el.textContent = msg;
            el.classList.remove("d-none");
        }
    }

    function validateFinite(raw, label, minVal, maxVal, allowZero = false) {
        const val = Number(raw);
        if (raw === "" || raw === null || Number.isNaN(val) || !Number.isFinite(val)) {
            throw new Error(`${label} must be a valid number.`);
        }
        if (!allowZero && val === 0) {
            throw new Error(`${label} must be greater than zero.`);
        }
        if (minVal !== null && val < minVal) {
            throw new Error(`${label} must be at least ${minVal}.`);
        }
        if (maxVal !== null && val > maxVal) {
            throw new Error(`${label} cannot exceed ${maxVal.toLocaleString("en-US")}.`);
        }
        return val;
    }

    // 1. SIP Calculator + Chart.js
    function initSipCalculator() {
        const form = document.getElementById("sipCalcForm");
        if (!form) return;
        let sipChart = null;
        const errEl = document.getElementById("sipError");

        function compute() {
            try {
                showErr(errEl, "");
                const monthly = validateFinite(document.getElementById("sipMonthly").value, "Monthly SIP amount", 1, 1e9);
                const ratePct = validateFinite(document.getElementById("sipRate").value, "Annual return rate (%)", 0, 100, true);
                const years = validateFinite(document.getElementById("sipYears").value, "Duration (years)", 1, 80);

                const months = Math.round(years * 12);
                const r = ratePct / 12 / 100;
                const invested = monthly * months;
                const total = r === 0 ? invested : monthly * (((Math.pow(1 + r, months) - 1) / r) * (1 + r));
                const gain = total - invested;

                document.getElementById("sipOutInvested").textContent = fmtINR(invested);
                document.getElementById("sipOutGain").textContent = fmtINR(gain);
                document.getElementById("sipOutTotal").textContent = fmtINR(total);

                const labels = [];
                const invSeries = [];
                const valSeries = [];
                for (let y = 1; y <= Math.ceil(years); y++) {
                    const m = Math.min(y * 12, months);
                    const invY = monthly * m;
                    const valY = r === 0 ? invY : monthly * (((Math.pow(1 + r, m) - 1) / r) * (1 + r));
                    labels.push(`Yr ${y}`);
                    invSeries.push(Math.round(invY));
                    valSeries.push(Math.round(valY));
                }

                const ctx = document.getElementById("sipChart");
                if (ctx && typeof Chart !== "undefined") {
                    if (sipChart) sipChart.destroy();
                    sipChart = new Chart(ctx, {
                        type: "bar",
                        data: {
                            labels,
                            datasets: [
                                { label: "Invested", data: invSeries, backgroundColor: "#64748b", borderRadius: 4 },
                                { label: "Estimated Total Value", data: valSeries, backgroundColor: "#0ea5e9", borderRadius: 4 }
                            ]
                        },
                        options: {
                            responsive: true,
                            maintainAspectRatio: false,
                            scales: { y: { beginAtZero: true } }
                        }
                    });
                }
            } catch (e) {
                showErr(errEl, e.message);
            }
        }

        form.addEventListener("submit", (e) => { e.preventDefault(); compute(); });
        form.querySelectorAll("input").forEach((inp) => inp.addEventListener("input", compute));
        compute();
    }

    // 2. Lumpsum & CAGR
    function initLumpsumCagr() {
        const lumpForm = document.getElementById("lumpsumCalcForm");
        if (lumpForm) {
            const errEl = document.getElementById("lumpError");
            const computeLump = () => {
                try {
                    showErr(errEl, "");
                    const p = validateFinite(document.getElementById("lumpPrincipal").value, "Initial amount", 1, 1e10);
                    const r = validateFinite(document.getElementById("lumpRate").value, "Assumed rate (%)", 0, 100, true) / 100;
                    const y = validateFinite(document.getElementById("lumpYears").value, "Years", 0.5, 80);
                    const total = p * Math.pow(1 + r, y);
                    document.getElementById("lumpOutInvested").textContent = fmtINR(p);
                    document.getElementById("lumpOutGain").textContent = fmtINR(total - p);
                    document.getElementById("lumpOutTotal").textContent = fmtINR(total);
                } catch (e) {
                    showErr(errEl, e.message);
                }
            };
            lumpForm.addEventListener("submit", (e) => { e.preventDefault(); computeLump(); });
            lumpForm.querySelectorAll("input").forEach((i) => i.addEventListener("input", computeLump));
            computeLump();
        }

        const cagrForm = document.getElementById("cagrCalcForm");
        if (cagrForm) {
            const errEl = document.getElementById("cagrError");
            const computeCagr = () => {
                try {
                    showErr(errEl, "");
                    const start = validateFinite(document.getElementById("cagrInitial").value, "Initial value", 0.01, 1e12);
                    const end = validateFinite(document.getElementById("cagrFinal").value, "Final value", 0, 1e12, true);
                    const yrs = validateFinite(document.getElementById("cagrYears").value, "Years", 0.01, 100);
                    const cagr = end === 0 ? -100 : (Math.pow(end / start, 1 / yrs) - 1) * 100;
                    const absRet = ((end - start) / start) * 100;
                    document.getElementById("cagrOutPct").textContent = `${fmtNum(cagr)}%`;
                    document.getElementById("cagrOutAbs").textContent = `${fmtNum(absRet)}%`;
                    document.getElementById("cagrOutGain").textContent = fmtNum(end - start);
                } catch (e) {
                    showErr(errEl, e.message);
                }
            };
            cagrForm.addEventListener("submit", (e) => { e.preventDefault(); computeCagr(); });
            cagrForm.querySelectorAll("input").forEach((i) => i.addEventListener("input", computeCagr));
            computeCagr();
        }
    }

    // 3. Margin Calculator (uses DB-configured margin_rules option attributes)
    function initMarginCalculator() {
        const form = document.getElementById("marginCalcForm");
        if (!form) return;
        const select = document.getElementById("marginRuleSelect");
        const metaEl = document.getElementById("marginRuleMeta");
        const pctInput = document.getElementById("marginPctInput");
        const levInput = document.getElementById("marginLeverageInput");
        const errEl = document.getElementById("marginError");

        function syncRuleMeta() {
            const opt = select && select.options[select.selectedIndex];
            if (!opt) return;
            const rulePct = opt.dataset.marginPct;
            const ruleLev = opt.dataset.maxLeverage;
            const srcUrl = opt.dataset.sourceUrl;
            const notes = opt.dataset.notes;
            if (rulePct !== "") {
                pctInput.value = rulePct;
            } else {
                pctInput.value = "";
            }
            if (ruleLev !== "") {
                levInput.placeholder = `Configured max ${ruleLev}x`;
            } else {
                levInput.placeholder = "Optional (overrides Margin % if > 1)";
            }
            let text = notes || "";
            if (rulePct === "") {
                text = "Not yet configured in Admin — enter margin % or leverage manually.";
            }
            if (metaEl) {
                metaEl.textContent = text;
                if (srcUrl) {
                    const link = document.createElement("a");
                    link.href = srcUrl;
                    link.target = "_blank";
                    link.rel = "noopener noreferrer";
                    link.className = "ms-2";
                    link.textContent = "Source";
                    metaEl.appendChild(link);
                }
            }
        }

        function compute() {
            try {
                showErr(errEl, "");
                const price = validateFinite(document.getElementById("marginPrice").value, "Price", 0.01, 1e9);
                const qty = validateFinite(document.getElementById("marginQuantity").value, "Quantity", 1, 1e8);
                const orderValue = price * qty;
                if (orderValue > 1e12) throw new Error("Order value exceeds maximum limit.");

                let effPct = null;
                const levRaw = (levInput.value || "").trim();
                if (levRaw !== "") {
                    const lev = validateFinite(levRaw, "Leverage", 1, 100);
                    if (lev > 1) effPct = 100 / lev;
                }
                if (effPct === null) {
                    const pctRaw = (pctInput.value || "").trim();
                    if (pctRaw === "") {
                        document.getElementById("marginOutOrderValue").textContent = fmtINR(orderValue);
                        document.getElementById("marginOutRequired").textContent = "Not yet available";
                        document.getElementById("marginOutPct").textContent = "Not yet available";
                        document.getElementById("marginOutLeverage").textContent = "Not yet available";
                        return;
                    }
                    effPct = validateFinite(pctRaw, "Margin %", 0.1, 100);
                }

                const effLev = 100 / effPct;
                const reqMargin = orderValue * (effPct / 100);
                document.getElementById("marginOutOrderValue").textContent = fmtINR(orderValue);
                document.getElementById("marginOutRequired").textContent = fmtINR(reqMargin);
                document.getElementById("marginOutPct").textContent = `${fmtNum(effPct)}%`;
                document.getElementById("marginOutLeverage").textContent = `${fmtNum(effLev)}x`;
            } catch (e) {
                showErr(errEl, e.message);
            }
        }

        if (select) {
            select.addEventListener("change", () => { syncRuleMeta(); compute(); });
            syncRuleMeta();
        }
        form.addEventListener("submit", (e) => { e.preventDefault(); compute(); });
        form.querySelectorAll("input").forEach((inp) => inp.addEventListener("input", compute));
        compute();
    }

    // 4. Position Size Calculator
    function initPositionSize() {
        const form = document.getElementById("posSizeForm");
        if (!form) return;
        const errEl = document.getElementById("posError");
        function compute() {
            try {
                showErr(errEl, "");
                const cap = validateFinite(document.getElementById("posCapital").value, "Trading capital", 1, 1e12);
                const riskPct = validateFinite(document.getElementById("posRiskPct").value, "Risk per trade (%)", 0.01, 100);
                const entry = validateFinite(document.getElementById("posEntry").value, "Entry price", 0.0001, 1e9);
                const stop = validateFinite(document.getElementById("posStop").value, "Stop-loss price", 0.0001, 1e9);
                if (Math.abs(entry - stop) < 1e-9) {
                    throw new Error("Stop-loss price cannot equal entry price.");
                }
                const dir = entry > stop ? "Long Setup" : "Short Setup";
                const riskAmt = cap * (riskPct / 100);
                const riskUnit = Math.abs(entry - stop);
                const shares = Math.floor(riskAmt / riskUnit);
                const posVal = shares * entry;
                const allocPct = (posVal / cap) * 100;

                document.getElementById("posOutDirection").textContent = dir;
                document.getElementById("posOutRiskAmt").textContent = fmtINR(riskAmt);
                document.getElementById("posOutRiskUnit").textContent = fmtNum(riskUnit);
                document.getElementById("posOutShares").textContent = String(shares);
                document.getElementById("posOutValue").textContent = fmtINR(posVal);
                document.getElementById("posOutAllocPct").textContent = `${fmtNum(allocPct)}%`;
            } catch (e) {
                showErr(errEl, e.message);
            }
        }
        form.addEventListener("submit", (e) => { e.preventDefault(); compute(); });
        form.querySelectorAll("input").forEach((i) => i.addEventListener("input", compute));
        compute();
    }

    // 5. Risk-Reward Calculator
    function initRiskReward() {
        const form = document.getElementById("rrCalcForm");
        if (!form) return;
        const errEl = document.getElementById("rrError");
        function compute() {
            try {
                showErr(errEl, "");
                const entry = validateFinite(document.getElementById("rrEntry").value, "Entry price", 0.0001, 1e9);
                const stop = validateFinite(document.getElementById("rrStop").value, "Stop-loss price", 0.0001, 1e9);
                const target = validateFinite(document.getElementById("rrTarget").value, "Target price", 0.0001, 1e9);
                let dir = "";
                if (entry > stop && target > entry) dir = "Long Setup";
                else if (entry < stop && target < entry) dir = "Short Setup";
                else throw new Error("Target and stop-loss must lie on opposite sides of entry price.");

                const riskUnit = Math.abs(entry - stop);
                const rewardUnit = Math.abs(target - entry);
                const rr = rewardUnit / riskUnit;
                const breakeven = (1 / (1 + rr)) * 100;

                const wrRaw = (document.getElementById("rrWinRate").value || "").trim();
                let expText = "-";
                if (wrRaw !== "") {
                    const wr = validateFinite(wrRaw, "Win rate (%)", 0, 100, true) / 100;
                    const exp = wr * rr - (1 - wr);
                    expText = `${fmtNum(exp, 3)} R`;
                }

                document.getElementById("rrOutDirection").textContent = dir;
                document.getElementById("rrOutRatio").textContent = `1 : ${fmtNum(rr)}`;
                document.getElementById("rrOutBreakeven").textContent = `${fmtNum(breakeven)}%`;
                document.getElementById("rrOutExpectancy").textContent = expText;
                document.getElementById("rrOutRiskUnit").textContent = fmtNum(riskUnit);
                document.getElementById("rrOutRewardUnit").textContent = fmtNum(rewardUnit);
            } catch (e) {
                showErr(errEl, e.message);
            }
        }
        form.addEventListener("submit", (e) => { e.preventDefault(); compute(); });
        form.querySelectorAll("input").forEach((i) => i.addEventListener("input", compute));
        compute();
    }

    // 6. Pivot Point Calculator
    function initPivotCalculator() {
        const form = document.getElementById("pivotCalcForm");
        if (!form) return;
        const errEl = document.getElementById("pivotError");

        function fillTable(tableId, rows) {
            const tbody = document.querySelector(`#${tableId} tbody`);
            if (!tbody) return;
            tbody.innerHTML = rows.map(([k, v, cls]) => (
                `<tr><td class="fw-semibold ${cls || ""}">${k}</td><td class="text-end fw-bold">${fmtNum(v)}</td></tr>`
            )).join("");
        }

        function compute() {
            try {
                showErr(errEl, "");
                const h = validateFinite(document.getElementById("pivotHigh").value, "High price", 0.0001, 1e9);
                const l = validateFinite(document.getElementById("pivotLow").value, "Low price", 0.0001, 1e9);
                const c = validateFinite(document.getElementById("pivotClose").value, "Close price", 0.0001, 1e9);
                if (h < l) throw new Error("High must be greater than or equal to Low.");
                if (c < l || c > h) throw new Error("Close must lie between Low and High.");

                const rng = h - l;
                const pp = (h + l + c) / 3;

                fillTable("pivotClassicTable", [
                    ["R3", h + 2 * (pp - l), "text-danger"],
                    ["R2", pp + rng, "text-danger"],
                    ["R1", 2 * pp - l, "text-danger"],
                    ["PP", pp, "text-primary"],
                    ["S1", 2 * pp - h, "text-success"],
                    ["S2", pp - rng, "text-success"],
                    ["S3", l - 2 * (h - pp), "text-success"],
                ]);

                fillTable("pivotFibTable", [
                    ["R3 (1.000)", pp + rng, "text-danger"],
                    ["R2 (0.618)", pp + 0.618 * rng, "text-danger"],
                    ["R1 (0.382)", pp + 0.382 * rng, "text-danger"],
                    ["PP", pp, "text-primary"],
                    ["S1 (0.382)", pp - 0.382 * rng, "text-success"],
                    ["S2 (0.618)", pp - 0.618 * rng, "text-success"],
                    ["S3 (1.000)", pp - rng, "text-success"],
                ]);

                fillTable("pivotCamTable", [
                    ["R4", c + rng * (1.1 / 2), "text-danger"],
                    ["R3", c + rng * (1.1 / 4), "text-danger"],
                    ["R2", c + rng * (1.1 / 6), "text-danger"],
                    ["R1", c + rng * (1.1 / 12), "text-danger"],
                    ["S1", c - rng * (1.1 / 12), "text-success"],
                    ["S2", c - rng * (1.1 / 6), "text-success"],
                    ["S3", c - rng * (1.1 / 4), "text-success"],
                    ["S4", c - rng * (1.1 / 2), "text-success"],
                ]);
            } catch (e) {
                showErr(errEl, e.message);
            }
        }
        form.addEventListener("submit", (e) => { e.preventDefault(); compute(); });
        form.querySelectorAll("input").forEach((i) => i.addEventListener("input", compute));
        compute();
    }

    // 7. Equity Capital Gains Tax Estimator
    function initTaxCalculator() {
        const form = document.getElementById("taxCalcForm");
        if (!form) return;
        const errEl = document.getElementById("taxError");
        const hintEl = document.getElementById("taxRuleHint");
        const rateInput = document.getElementById("taxCustomRate");
        const exemptInput = document.getElementById("taxCustomExemption");
        const thresholdMonths = Number(form.dataset.ltcgMonths || 12);

        function syncConfiguredRate() {
            const months = Number(document.getElementById("taxMonths").value || 0);
            const isLong = months >= thresholdMonths;
            const cfgRate = isLong ? form.dataset.ltcgRate : form.dataset.stcgRate;
            if (cfgRate !== "") {
                rateInput.value = cfgRate;
                if (hintEl) hintEl.textContent = `Using admin-configured ${isLong ? "LTCG" : "STCG"} rate (${cfgRate}%).`;
            } else {
                if (hintEl) hintEl.textContent = `${isLong ? "LTCG" : "STCG"} rate is not yet configured in Admin — enter a custom tax rate % above to estimate.`;
            }
        }

        function compute() {
            try {
                showErr(errEl, "");
                const buy = validateFinite(document.getElementById("taxBuy").value, "Purchase value", 0, 1e12, true);
                const sell = validateFinite(document.getElementById("taxSell").value, "Sale value", 0, 1e12, true);
                const months = validateFinite(document.getElementById("taxMonths").value, "Holding months", 0, 1200, true);
                const isLong = months >= thresholdMonths;
                const cat = isLong ? "LTCG (Long-Term)" : "STCG (Short-Term)";
                const gross = sell - buy;

                document.getElementById("taxOutCategory").textContent = cat;
                document.getElementById("taxOutGross").textContent = fmtINR(gross);

                if (gross <= 0) {
                    document.getElementById("taxOutExempt").textContent = fmtINR(0);
                    document.getElementById("taxOutEstimated").textContent = fmtINR(0);
                    document.getElementById("taxOutNet").textContent = fmtINR(gross);
                    return;
                }

                const rateRaw = (rateInput.value || "").trim();
                if (rateRaw === "") {
                    document.getElementById("taxOutExempt").textContent = "Not yet available";
                    document.getElementById("taxOutEstimated").textContent = "Not yet available";
                    document.getElementById("taxOutNet").textContent = "Not yet available";
                    return;
                }
                const ratePct = validateFinite(rateRaw, "Tax rate %", 0, 100, true);
                const exemptCap = isLong ? validateFinite(exemptInput.value || 0, "Exemption", 0, 1e12, true) : 0;
                const exemptApplied = isLong ? Math.min(gross, exemptCap) : 0;
                const taxable = Math.max(0, gross - exemptApplied);
                const taxAmt = taxable * (ratePct / 100);
                const netGain = gross - taxAmt;

                document.getElementById("taxOutExempt").textContent = fmtINR(exemptApplied);
                document.getElementById("taxOutEstimated").textContent = fmtINR(taxAmt);
                document.getElementById("taxOutNet").textContent = fmtINR(netGain);
            } catch (e) {
                showErr(errEl, e.message);
            }
        }

        document.getElementById("taxMonths").addEventListener("input", () => { syncConfiguredRate(); compute(); });
        form.addEventListener("submit", (e) => { e.preventDefault(); compute(); });
        form.querySelectorAll("input").forEach((i) => {
            if (i.id !== "taxMonths") i.addEventListener("input", compute);
        });
        syncConfiguredRate();
        compute();
    }

    document.addEventListener("DOMContentLoaded", () => {
        initSipCalculator();
        initLumpsumCagr();
        initMarginCalculator();
        initPositionSize();
        initRiskReward();
        initPivotCalculator();
        initTaxCalculator();
    });
})();
