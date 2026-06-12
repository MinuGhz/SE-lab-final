(function () {
    const tabs = document.querySelectorAll(".side-tab");
    const panels = document.querySelectorAll(".panel");
    const scanStatus = document.getElementById("scanStatus");
    const rankAll = document.getElementById("rankAll");
    const saveSettings = document.getElementById("saveSettings");
    const refreshInput = document.getElementById("refreshInterval");
    const settingsInput = document.getElementById("settingsInterval");
    const scanProgress = document.getElementById("scanProgress");
    const scanProgressLabel = document.getElementById("scanProgressLabel");
    const scanProgressPercent = document.getElementById("scanProgressPercent");
    const scanProgressBar = document.getElementById("scanProgressBar");
    const toastStack = document.getElementById("toastStack");
    const liveLatencyToggle = document.getElementById("liveLatencyToggle");
    const liveLatencyInterval = document.getElementById("liveLatencyInterval");
    const latencyChartBox = document.getElementById("latencyChartBox");
    const latencyCanvas = document.getElementById("latencyChart");
    const latencyLegend = document.getElementById("latencyLegend");
    const exportCsv = document.getElementById("exportCsv");
    const exportJson = document.getElementById("exportJson");
    const exportMarkdown = document.getElementById("exportMarkdown");
    const printReport = document.getElementById("printReport");
    const service = document.body.dataset.service || "all";
    const hasResults = document.body.dataset.hasResults === "true";
    const seenTimeouts = new Set();
    const colors = ["#2563eb", "#16a34a", "#ef4444", "#8b5cf6", "#f97316", "#06b6d4", "#64748b"];
    const latencySeries = new Map();
    let currentResults = [];
    let currentLogs = [];
    let scanPollTimer = null;
    let latestPollTimer = null;
    let liveLatencyTimer = null;
    let latencyBusy = false;
    let liveLatencyActive = false;

    tabs.forEach((tab) => {
        tab.addEventListener("click", () => {
            tabs.forEach((item) => item.classList.remove("active"));
            panels.forEach((panel) => panel.classList.remove("active"));
            tab.classList.add("active");
            document.getElementById(tab.dataset.panel).classList.add("active");
            if (tab.dataset.panel === "mirrors") loadMirrors();
            if (tab.dataset.panel === "reports") renderReport();
        });
    });

    function statusLabel(status) {
        if (status === "online") return "آنلاین";
        if (status === "offline") return "آفلاین";
        return "نامشخص";
    }

    function levelLabel(level) {
        if (level === "error") return "خطا";
        if (level === "warning") return "هشدار";
        if (level === "debug") return "جزئیات";
        return "اطلاع";
    }

    function sortResults(results) {
        return [...results].sort((a, b) => {
            const scoreDelta = Number(b.score || 0) - Number(a.score || 0);
            if (scoreDelta !== 0) return scoreDelta;
            return Number(a.latency_ms || 999999) - Number(b.latency_ms || 999999);
        }).map((item, index) => ({...item, rank: index + 1}));
    }

    function setProgress(percent, label, current, total) {
        const safePercent = Math.max(0, Math.min(100, Math.round(percent)));
        scanProgress.setAttribute("aria-hidden", "false");
        scanProgressBar.style.width = `${safePercent}%`;
        scanProgressPercent.textContent = `${safePercent}٪`;
        scanProgressLabel.textContent = total ? `${label} (${current}/${total})` : label;
    }

    function finishProgress(success) {
        setProgress(success ? 100 : 0, success ? "اسکن کامل شد" : "اسکن با خطا متوقف شد");
        if (success) {
            setTimeout(() => scanProgress.setAttribute("aria-hidden", "true"), 2200);
        }
    }

    function showToast(alert) {
        const key = `${alert.base_url || ""}:${alert.service || ""}`;
        if (seenTimeouts.has(key)) return;
        seenTimeouts.add(key);
        const toast = document.createElement("div");
        toast.className = "toast";
        toast.innerHTML = `<strong>${alert.provider || "میرور"} پاسخ نداد</strong>${alert.message || "این میرور در زمان استاندارد پاسخ نداد. برای بررسی آنلاین شدن احتمالی، timeout را افزایش دهید."}`;
        toastStack.appendChild(toast);
        setTimeout(() => toast.remove(), 9000);
    }

    function renderRanking(results) {
        const body = document.getElementById("rankingBody");
        const ranked = sortResults(results || []);
        currentResults = ranked;
        renderReport();
        if (!ranked.length) {
            body.innerHTML = '<tr><td colspan="9" class="empty">نتیجه‌ای برای نمایش وجود ندارد.</td></tr>';
            return;
        }
        body.innerHTML = ranked.map((item) => `
            <tr>
                <td>${item.rank}</td>
                <td><strong>${item.provider_persian || item.provider}</strong><small>${item.base_url}</small></td>
                <td><span class="service-chip"><img src="/static/monitor/icons/${item.icon}" alt=""> ${item.service_name}</span></td>
                <td><span class="status ${item.status}"></span>${statusLabel(item.status)}</td>
                <td>${item.latency_ms == null ? "-" : Math.round(item.latency_ms) + " ms"}</td>
                <td>${item.download_kbps == null ? "-" : Math.round(item.download_kbps) + " KB/s"}</td>
                <td>${item.upload}</td>
                <td>${item.freshness_seconds == null ? "N/A" : item.freshness_seconds + "s"}</td>
                <td><strong>${Number(item.score).toFixed(1)}</strong></td>
            </tr>
        `).join("");
    }

    function renderLogs(logs) {
        const body = document.getElementById("logBody");
        if (!body || !logs || !logs.length) return;
        currentLogs = logs;
        body.innerHTML = logs.map((log) => `
            <tr class="level-row-${log.level}">
                <td>${log.time || new Date(log.created_at).toLocaleTimeString("fa-IR")}</td>
                <td><span class="level ${log.level}">${levelLabel(log.level)}</span></td>
                <td>${log.mirror_name || "-"}</td>
                <td>${log.message}</td>
            </tr>
        `).join("");
    }

    function serviceName(slug) {
        return {
            pypi: "PyPI",
            npm: "npm",
            debian: "Debian",
            ubuntu: "Ubuntu",
            docker: "Docker"
        }[slug] || slug;
    }

    function average(values) {
        const clean = values.filter((value) => value != null && !Number.isNaN(Number(value)));
        if (!clean.length) return null;
        return clean.reduce((sum, value) => sum + Number(value), 0) / clean.length;
    }

    function renderReport() {
        const total = currentResults.length;
        const online = currentResults.filter((item) => item.status === "online");
        const offline = currentResults.filter((item) => item.status !== "online");
        const best = currentResults[0];
        const avgLatency = average(online.map((item) => item.latency_ms));
        const avgScore = average(currentResults.map((item) => item.score));
        const onlineRatio = total ? Math.round((online.length / total) * 100) : 0;

        document.getElementById("reportBestScore").textContent = best ? Number(best.score || 0).toFixed(1) : "N/A";
        document.getElementById("reportBestMirror").textContent = best ? `${best.provider_persian || best.provider} / ${serviceName(best.service)}` : "هنوز داده‌ای ثبت نشده است";
        document.getElementById("reportOnlineRatio").textContent = `${onlineRatio}٪`;
        document.getElementById("reportOnlineCount").textContent = `${online.length} از ${total} endpoint`;
        document.getElementById("reportAvgLatency").textContent = avgLatency == null ? "N/A" : `${Math.round(avgLatency)} ms`;

        const headline = best
            ? `بهترین انتخاب فعلی: ${best.provider_persian || best.provider} با امتیاز ${Number(best.score || 0).toFixed(1)}`
            : "برای ساخت گزارش، یک اسکن اجرا کنید.";
        document.getElementById("reportHeadline").textContent = headline;
        document.getElementById("reportNarrative").textContent = best
            ? `در آخرین داده‌ها ${online.length} مورد از ${total} endpoint آنلاین هستند. میانگین تاخیر endpointهای آنلاین ${avgLatency == null ? "نامشخص" : Math.round(avgLatency) + " ms"} است و میانگین امتیاز کل ${avgScore == null ? "N/A" : avgScore.toFixed(1)} محاسبه شده است.`
            : "این بخش بعد از دریافت نتایج، بهترین میرور، درصد آنلاین، میانگین تاخیر و وضعیت سرویس‌ها را به زبان قابل ارائه خلاصه می‌کند.";

        const byService = new Map();
        currentResults.forEach((item) => {
            if (!byService.has(item.service)) byService.set(item.service, []);
            byService.get(item.service).push(item);
        });
        const serviceReport = document.getElementById("serviceReport");
        serviceReport.innerHTML = byService.size ? [...byService.entries()].map(([slug, items]) => {
            const serviceOnline = items.filter((item) => item.status === "online").length;
            const serviceRatio = Math.round((serviceOnline / items.length) * 100);
            const serviceScore = average(items.map((item) => item.score));
            return `
                <div class="service-report-row">
                    <b>${serviceName(slug)}</b>
                    <div class="service-report-bar"><i style="width:${serviceRatio}%"></i></div>
                    <small>${serviceOnline}/${items.length} | ${serviceScore == null ? "N/A" : serviceScore.toFixed(1)}</small>
                </div>
            `;
        }).join("") : '<p class="empty">هنوز داده‌ای برای تحلیل سرویس‌ها وجود ندارد.</p>';

        const slowest = [...online].sort((a, b) => Number(b.latency_ms || 0) - Number(a.latency_ms || 0))[0];
        const fastest = [...online].sort((a, b) => Number(a.latency_ms || 999999) - Number(b.latency_ms || 999999))[0];
        const highlights = [];
        if (best) highlights.push(`رتبه اول بر اساس امتیاز ترکیبی، ${best.provider_persian || best.provider} برای ${serviceName(best.service)} است.`);
        if (fastest) highlights.push(`کمترین تاخیر ثبت‌شده مربوط به ${fastest.provider_persian || fastest.provider} با ${Math.round(fastest.latency_ms)} ms است.`);
        if (slowest) highlights.push(`بیشترین تاخیر بین موارد آنلاین مربوط به ${slowest.provider_persian || slowest.provider} است و برای تصمیم نهایی باید با امتیاز ترکیبی مقایسه شود.`);
        if (offline.length) highlights.push(`${offline.length} endpoint آفلاین یا ناموفق ثبت شده‌اند و در رتبه‌بندی با امتیاز صفر جریمه می‌شوند.`);
        highlights.push("آپلود به‌درستی N/A گزارش می‌شود، چون mirrorهای عمومی بسته‌ها مقصد آپلود کلاینت نیستند.");
        document.getElementById("reportHighlights").innerHTML = highlights.map((item) => `<li>${item}</li>`).join("");
    }

    function downloadText(filename, mimeType, content) {
        const blob = new Blob([content], {type: `${mimeType};charset=utf-8`});
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);
    }

    function csvEscape(value) {
        const text = value == null ? "" : String(value);
        return `"${text.replace(/"/g, '""')}"`;
    }

    function exportReportCsv() {
        const headers = ["rank", "provider", "service", "status", "latency_ms", "download_kbps", "upload", "freshness_seconds", "score", "base_url"];
        const rows = currentResults.map((item) => headers.map((key) => csvEscape(item[key])).join(","));
        downloadText("mirror-ranking-report.csv", "text/csv", [headers.join(","), ...rows].join("\n"));
    }

    function exportReportJson() {
        downloadText("mirror-ranking-report.json", "application/json", JSON.stringify({generated_at: new Date().toISOString(), results: currentResults, logs: currentLogs}, null, 2));
    }

    function exportReportMarkdown() {
        const lines = [
            "# Mirror Ranking Report",
            "",
            `Generated at: ${new Date().toISOString()}`,
            "",
            "| Rank | Provider | Service | Status | Latency | Score |",
            "| --- | --- | --- | --- | --- | --- |",
            ...currentResults.map((item) => `| ${item.rank} | ${item.provider_persian || item.provider} | ${serviceName(item.service)} | ${item.status} | ${item.latency_ms == null ? "N/A" : Math.round(item.latency_ms) + " ms"} | ${Number(item.score || 0).toFixed(1)} |`)
        ];
        downloadText("mirror-ranking-report.md", "text/markdown", lines.join("\n"));
    }

    function applyScanPayload(payload) {
        renderRanking(payload.results || []);
        renderLogs(payload.logs || []);
        (payload.timeout_alerts || []).forEach(showToast);
        if (payload.active) {
            rankAll.disabled = true;
            scanStatus.textContent = "در حال اسکن...";
            setProgress(payload.percent || 0, "اسکن در حال انجام است", payload.current || 0, payload.total || 0);
        } else {
            rankAll.disabled = false;
            if (payload.error) {
                scanStatus.textContent = "خطا در اسکن";
                finishProgress(false);
            } else if ((payload.percent || 0) >= 100 || (payload.total || 0) > 0) {
                scanStatus.textContent = "اسکن کامل شد";
                finishProgress(true);
            }
            stopScanPolling();
        }
    }

    async function fetchScanStatus() {
        const response = await fetch(`/api/runs/status/?service=${encodeURIComponent(service)}`);
        if (!response.ok) return;
        const payload = await response.json();
        applyScanPayload(payload);
    }

    function startScanPolling() {
        clearInterval(scanPollTimer);
        fetchScanStatus();
        scanPollTimer = setInterval(fetchScanStatus, 1000);
    }

    function stopScanPolling() {
        clearInterval(scanPollTimer);
        scanPollTimer = null;
    }

    async function runScan(reason) {
        const label = reason === "initial" ? "اولین اسکن خودکار شروع شد" : "اسکن سراسری شروع شد";
        scanStatus.textContent = "در حال اسکن...";
        rankAll.disabled = true;
        setProgress(0, label, 0, 0);
        renderLogs([{
            level: "info",
            time: new Date().toLocaleTimeString("fa-IR"),
            mirror_name: "-",
            message: label
        }]);
        const response = await fetch("/api/runs/", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({service: "all", rank_all: true})
        });
        if (response.ok) {
            applyScanPayload(await response.json());
            startScanPolling();
        } else {
            scanStatus.textContent = "خطا در شروع اسکن";
            finishProgress(false);
            rankAll.disabled = false;
        }
    }

    async function saveInterval() {
        const value = Number(refreshInput.value || settingsInput.value);
        const response = await fetch("/api/settings/", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({refresh_interval_seconds: value})
        });
        if (response.ok) {
            if (settingsInput) settingsInput.value = value;
            if (refreshInput) refreshInput.value = value;
            scanStatus.textContent = "تنظیمات ذخیره شد";
        } else {
            scanStatus.textContent = "خطا در ذخیره تنظیمات";
        }
    }

    async function loadMirrors() {
        const container = document.getElementById("mirrorList");
        container.innerHTML = '<p class="empty">در حال خواندن میرورها...</p>';
        const response = await fetch(`/api/mirrors/?service=${encodeURIComponent(service)}`);
        const payload = await response.json();
        container.innerHTML = payload.mirrors.map((item) => `
            <article class="mirror-item">
                <header>
                    <strong>${item.provider_persian || item.provider}</strong>
                    <span><span class="status ${item.status}"></span>${statusLabel(item.status)}</span>
                </header>
                <span>${item.service_persian}</span>
                <a href="${item.base_url}" target="_blank" rel="noreferrer">${item.base_url}</a>
                <small>${item.last_error || "خطایی ثبت نشده است."}</small>
                <a href="${item.source_url}" target="_blank" rel="noreferrer">منبع تایید endpoint</a>
            </article>
        `).join("");
    }

    function drawLatencyChart() {
        const ctx = latencyCanvas.getContext("2d");
        const width = latencyCanvas.width;
        const height = latencyCanvas.height;
        const pad = {top: 22, right: 18, bottom: 34, left: 42};
        ctx.clearRect(0, 0, width, height);
        ctx.fillStyle = "#fff";
        ctx.fillRect(0, 0, width, height);

        const allPoints = [...latencySeries.values()].flat().filter((point) => point.latency_ms != null);
        const maxLatency = Math.max(150, ...allPoints.map((point) => point.latency_ms || 0));
        ctx.strokeStyle = "#e2e8f0";
        ctx.lineWidth = 1;
        ctx.fillStyle = "#64748b";
        ctx.font = "11px Tahoma";
        for (let i = 0; i <= 4; i += 1) {
            const y = pad.top + ((height - pad.top - pad.bottom) * i) / 4;
            ctx.beginPath();
            ctx.moveTo(pad.left, y);
            ctx.lineTo(width - pad.right, y);
            ctx.stroke();
            const label = Math.round(maxLatency - (maxLatency * i) / 4);
            ctx.fillText(String(label), 8, y + 4);
        }

        [...latencySeries.entries()].forEach(([label, points], seriesIndex) => {
            const valid = points.filter((point) => point.latency_ms != null);
            if (valid.length < 1) return;
            ctx.strokeStyle = colors[seriesIndex % colors.length];
            ctx.lineWidth = 2;
            ctx.beginPath();
            valid.forEach((point, index) => {
                const x = pad.left + ((width - pad.left - pad.right) * index) / Math.max(1, valid.length - 1);
                const y = height - pad.bottom - ((height - pad.top - pad.bottom) * (point.latency_ms || 0)) / maxLatency;
                if (index === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            });
            ctx.stroke();
        });

        const now = new Date().toLocaleTimeString("fa-IR", {hour: "2-digit", minute: "2-digit"});
        ctx.fillStyle = "#64748b";
        ctx.fillText("اکنون " + now, width - 86, height - 12);
        latencyLegend.innerHTML = [...latencySeries.keys()].map((label, index) => `<span><i style="background:${colors[index % colors.length]}"></i>${label}</span>`).join("");
    }

    async function sampleLatency() {
        if (latencyBusy) return;
        latencyBusy = true;
        try {
            const response = await fetch(`/api/latency/sample/?service=${encodeURIComponent(service)}`);
            if (!response.ok) return;
            const payload = await response.json();
            (payload.timeout_alerts || []).forEach(showToast);
            (payload.samples || []).forEach((sample) => {
                if (!latencySeries.has(sample.label)) latencySeries.set(sample.label, []);
                const points = latencySeries.get(sample.label);
                points.push({time: Date.now(), latency_ms: sample.latency_ms});
                if (points.length > 40) points.shift();
            });
            drawLatencyChart();
        } finally {
            latencyBusy = false;
        }
    }

    function startLiveLatency() {
        liveLatencyActive = !liveLatencyActive;
        clearInterval(liveLatencyTimer);
        if (!liveLatencyActive) {
            liveLatencyToggle.textContent = "تاخیر زنده";
            latencyChartBox.classList.add("disabled");
            latencyChartBox.classList.remove("active");
            return;
        }
        liveLatencyToggle.textContent = "توقف تاخیر زنده";
        latencyChartBox.classList.remove("disabled");
        latencyChartBox.classList.add("active");
        sampleLatency();
        const intervalSeconds = Math.max(2, Number(liveLatencyInterval.value || 5));
        liveLatencyTimer = setInterval(sampleLatency, intervalSeconds * 1000);
    }

    function restartLiveLatencyTimer() {
        if (!liveLatencyActive) return;
        clearInterval(liveLatencyTimer);
        sampleLatency();
        const intervalSeconds = Math.max(2, Number(liveLatencyInterval.value || 5));
        liveLatencyTimer = setInterval(sampleLatency, intervalSeconds * 1000);
    }

    rankAll.addEventListener("click", () => runScan("manual"));
    saveSettings.addEventListener("click", saveInterval);
    liveLatencyToggle.addEventListener("click", startLiveLatency);
    liveLatencyInterval.addEventListener("change", restartLiveLatencyTimer);
    exportCsv.addEventListener("click", exportReportCsv);
    exportJson.addEventListener("click", exportReportJson);
    exportMarkdown.addEventListener("click", exportReportMarkdown);
    printReport.addEventListener("click", () => window.print());
    if (settingsInput && refreshInput) {
        settingsInput.addEventListener("change", () => { refreshInput.value = settingsInput.value; });
        refreshInput.addEventListener("change", () => { settingsInput.value = refreshInput.value; });
    }

    fetchScanStatus();
    if (!hasResults) {
        window.setTimeout(() => runScan("initial"), 350);
    }

    const interval = Number(document.body.dataset.refreshInterval || 0);
    if (interval >= 30) {
        latestPollTimer = setInterval(async () => {
            if (scanPollTimer) return;
            const response = await fetch(`/api/runs/latest/?service=${encodeURIComponent(service)}`);
            if (response.ok) {
                const payload = await response.json();
                renderRanking(payload.results || []);
                renderLogs(payload.logs || []);
            }
        }, interval * 1000);
    }
})();
