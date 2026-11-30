/**
 * Official catalogue adapter. The government workbook is published at the URL below.
 * This script deliberately fails closed until its workbook structure is mapped and tested.
 * Never publish raw multimedia in this repository: link to the source assets instead.
 */
import { createHash } from "node:crypto";
import { writeFile, mkdir, readFile } from "node:fs/promises";
import * as XLSX from "xlsx";
const sourceUrl = process.env.PRAWO_SOURCE_URL || "https://www.gov.pl/attachment/a5c6c329-28a5-4274-a1a8-e2813f0a51bd";
const version = process.env.PRAWO_SOURCE_VERSION || "07/2026";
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
