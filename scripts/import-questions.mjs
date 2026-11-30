/**
 * Fetch and inspect the latest official candidate question workbook.
 * Fails closed: this does not publish question data until the workbook mapping is reviewed.
 * Government multimedia is linked, not mirrored, because its licence differs from text.
 */
import { createHash } from "node:crypto";
import { readFile, writeFile, mkdir } from "node:fs/promises";
import * as XLSX from "xlsx";

const sourcePage = "https://www.gov.pl/web/infrastruktura/prawo-jazdy";
const pageResponse = await fetch(sourcePage, { headers: { "user-agent": "PrawoDrive educational catalogue checker" } });
if (!pageResponse.ok) throw new Error("Ministry page check failed: HTTP " + pageResponse.status);
const pageHtml = await pageResponse.text();

// The attachment URL is a GUID, so locate it through the visible catalogue filename.
const anchor = pageHtml.match(/<a\b[^>]*href=["']([^"']+)["'][^>]*>(?:(?!<\/a>)[\s\S])*?KATALOG(?:(?!<\/a>)[\s\S])*?\.xlsx(?:(?!<\/a>)[\s\S])*?<\/a>/i);
const sourceUrl = process.env.PRAWO_SOURCE_URL || (anchor?.[1] ? new URL(anchor[1], sourcePage).toString() : "");
if (!sourceUrl) throw new Error("Could not find the current XLSX catalogue link on the Ministry page; refusing to use a stale URL.");
const label = anchor?.[0] || "";
const versionMatch = label.match(/(\d{6})/);
const version = process.env.PRAWO_SOURCE_VERSION || (versionMatch ? versionMatch[1].slice(0, 2) + "/" + versionMatch[1].slice(2) : "unknown");

const response = await fetch(sourceUrl, { headers: { "user-agent": "PrawoDrive educational catalogue checker" } });
if (!response.ok) throw new Error("Catalogue download failed: HTTP " + response.status);
const bytes = Buffer.from(await response.arrayBuffer());
if (bytes.length < 1000) throw new Error("Downloaded catalogue is unexpectedly small; refusing import.");
const checksum = createHash("sha256").update(bytes).digest("hex");
const workbook = XLSX.read(bytes, { type: "buffer", cellDates: true });
const sheets = workbook.SheetNames.map(name => {
  const rows = XLSX.utils.sheet_to_json(workbook.Sheets[name], { header: 1, defval: null, blankrows: false });
  return { name, rows: rows.length, sample: rows.slice(0, 5) };
});

const manifestPath = new URL("../data/source-manifest.json", import.meta.url);
const inspectionPath = new URL("../data/workbook-inspection.json", import.meta.url);
let previous = null;
try { previous = JSON.parse(await readFile(manifestPath, "utf8")); } catch {}
await mkdir(new URL("../data/", import.meta.url), { recursive: true });
const manifest = {
  source: "Ministerstwo Infrastruktury",
  sourcePage,
  sourceUrl,
  version,
  checksum,
  bytes: bytes.length,
  checkedAt: previous?.checksum === checksum ? previous.checkedAt : new Date().toISOString(),
  status: "downloaded-needs-schema-validation",
  sheets: sheets.map(sheet => ({ name: sheet.name, rows: sheet.rows })),
  note: "Workbook structure inspection only. A reviewed field mapping and question-level validation are required before publishing imported questions."
};
await writeFile(manifestPath, JSON.stringify(manifest, null, 2) + "\n");
await writeFile(inspectionPath, JSON.stringify({ sourceUrl, version, checksum, inspectedAt: new Date().toISOString(), sheets }, null, 2) + "\n");
console.log("Catalogue checked: " + version + "; " + bytes.length + " bytes; sha256=" + checksum);
console.log("Inspect data/workbook-inspection.json and implement a verified mapping before publishing question data.");
