/**
 * Official catalogue adapter. The government workbook is published at the URL below.
 * This script deliberately fails closed until its workbook structure is mapped and tested.
 * Never publish raw multimedia in this repository: link to the source assets instead.
 */
import { createHash } from "node:crypto";
import { writeFile, mkdir, readFile } from "node:fs/promises";
import * as XLSX from "xlsx";
const sourcePage = "https://www.gov.pl/web/infrastruktura/prawo-jazdy";
const pageResponse = await fetch(sourcePage, { headers: { "user-agent": "PrawoDrive open-source educational importer" } });
if (!pageResponse.ok) throw new Error(`Ministry page check failed: HTTP ${pageResponse.status}`);
const pageHtml = await pageResponse.text();
const workbookLink = [...pageHtml.matchAll(/href=["']([^"']+\.xlsx(?:\?[^"']*)?)["']/gi)].map(m => m[1]).find(href => /KATALOG|katalog/i.test(decodeURIComponent(href)));
if (!workbookLink && !process.env.PRAWO_SOURCE_URL) throw new Error("Could not locate the current XLSX catalogue link on the Ministry page. Refusing to use a stale hard-coded file.");
const sourceUrl = process.env.PRAWO_SOURCE_URL || new URL(workbookLink, sourcePage).toString();
const filename = decodeURIComponent(sourceUrl.split("/").pop() || "");
const versionMatch = filename.match(/(\d{6})/);
const version = process.env.PRAWO_SOURCE_VERSION || (versionMatch ? `${versionMatch[1].slice(0,2)}/${versionMatch[1].slice(2)}` : filename || "unknown");
const out = new URL("../data/source-manifest.json", import.meta.url);
const inspectionOut = new URL("../data/workbook-inspection.json", import.meta.url);
const response = await fetch(sourceUrl, { headers: { "user-agent": "PrawoDrive open-source educational importer" } });
if (!response.ok) throw new Error(`Source download failed: HTTP ${response.status}`);
const bytes = Buffer.from(await response.arrayBuffer());
if (bytes.length < 1000) throw new Error("Downloaded catalogue is unexpectedly small; refusing import.");
const checksum = createHash("sha256").update(bytes).digest("hex");
await mkdir(new URL("../data/", import.meta.url), { recursive: true });
await writeFile(out, JSON.stringify({ source: "Ministerstwo Infrastruktury", sourceUrl, version, checksum, bytes: bytes.length, checkedAt: previous?.checksum === checksum ? previous.checkedAt : new Date().toISOString(), status: "downloaded-needs-schema-validation", sheets: sheets.map(s => ({ name: s.name, rows: s.rows })), note: "Workbook structure inspection only. A reviewed schema mapping and question-level validation are required before publishing imported questions." }, null, 2));
await writeFile(inspectionOut, JSON.stringify({ source: sourceUrl, version, checksum, inspectedAt: new Date().toISOString(), sheets }, null, 2));
console.log(`Catalogue downloaded: ${bytes.length} bytes; sha256=${checksum}`);
console.log("Workbook sheets inspected. Review data/workbook-inspection.json and implement a verified field mapping before publishing question data.");
