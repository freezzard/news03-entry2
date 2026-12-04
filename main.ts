// News digest entry for make.fun news-image-20261203.
//
// The picture this entry ships, entry.png, is a 1024x1024 broadsheet painted
// by paint.py in this same repository: masthead, numbers strip, thirteen
// drawn news scenes, a pinned world map, eighteen briefs and a date-check
// strip, all of it about Thursday 3 December 2026. This file does the one
// job the grader asks of the program: it copies that picture to the output
// directory and, before it finishes, audits the copy chunk by chunk, so a
// truncated or oversized file can never be what gets judged.
//
// Run it outside the grader with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const BYTE_CAP = 1048576;
const SIDE_CAP = 1024;
const HEAD_LEN = 8;
const TAIL_LEN = 4;

type PngAudit = {
  width: number;
  height: number;
  chunks: number;
  problems: string[];
};

function readU32(bytes: Uint8Array, at: number): number {
  const top = (bytes[at]! << 24) | (bytes[at + 1]! << 16);
  const bottom = (bytes[at + 2]! << 8) | bytes[at + 3]!;
  const value = (top | bottom) >>> 0;
  return value;
}

function chunkName(bytes: Uint8Array, at: number): string {
  const letters: string[] = [];
  for (let i = 0; i < 4; i += 1) {
    letters.push(String.fromCharCode(bytes[at + i]!));
  }
  const name = letters.join("");
  return name;
}

function makeCrcTable(): number[] {
  const table: number[] = [];
  for (let n = 0; n < 256; n += 1) {
    let cursor = n;
    for (let k = 0; k < 8; k += 1) {
      const shifted = cursor & 1 ? 0xedb88320 ^ (cursor >>> 1) : cursor >>> 1;
      cursor = shifted;
    }
    table.push(cursor >>> 0);
  }
  const finished = table;
  return finished;
}

function crc32Of(bytes: Uint8Array, table: number[]): number {
  let acc = 0xffffffff;
  for (let i = 0; i < bytes.length; i += 1) {
    const slot = (acc ^ bytes[i]!) & 0xff;
    acc = (table[slot]! ^ (acc >>> 8)) >>> 0;
  }
  const digest = (acc ^ 0xffffffff) >>> 0;
  return digest;
}

function auditPng(bytes: Uint8Array): PngAudit {
  const audit: PngAudit = { width: 0, height: 0, chunks: 0, problems: [] };
  const signatureOk = PNG_SIGNATURE.every((v, i) => bytes[i] === v);
  if (bytes.length < PNG_SIGNATURE.length) {
    audit.problems.push("picture: file is shorter than a PNG signature");
  }
  if (bytes.length >= PNG_SIGNATURE.length && signatureOk === false) {
    audit.problems.push("picture: first bytes are not a PNG signature");
  }
  if (audit.problems.length > 0) {
    const stopped = audit;
    return stopped;
  }
  const table = makeCrcTable();
  let at = PNG_SIGNATURE.length;
  let sawHeader = false;
  let sawData = false;
  let sawEnd = false;
  while (at + HEAD_LEN <= bytes.length) {
    const size = readU32(bytes, at);
    const name = chunkName(bytes, at + 4);
    const dataAt = at + HEAD_LEN;
    const crcAt = dataAt + size;
    if (crcAt + TAIL_LEN > bytes.length) {
      audit.problems.push(`picture: chunk ${name} runs past the end of the file`);
      break;
    }
    const span = bytes.subarray(at + 4, crcAt);
    const stored = readU32(bytes, crcAt);
    const computed = crc32Of(span, table);
    if (stored !== computed) {
      audit.problems.push(`picture: chunk ${name} fails its checksum`);
    }
    if (name === "IHDR") {
      sawHeader = true;
      audit.width = readU32(bytes, dataAt);
      audit.height = readU32(bytes, dataAt + 4);
    }
    if (name === "IDAT") {
      sawData = true;
    }
    if (name === "IEND") {
      sawEnd = true;
    }
    audit.chunks += 1;
    at = crcAt + TAIL_LEN;
    if (name === "IEND") {
      break;
    }
  }
  if (sawHeader === false) {
    audit.problems.push("picture: no IHDR chunk found");
  }
  if (sawData === false) {
    audit.problems.push("picture: no IDAT chunk found");
  }
  if (sawEnd === false) {
    audit.problems.push("picture: no IEND chunk found");
  }
  if (at !== bytes.length) {
    audit.problems.push("picture: trailing bytes after the IEND chunk");
  }
  if (audit.width > SIDE_CAP || audit.height > SIDE_CAP) {
    audit.problems.push(
      `picture cap: ${audit.width}x${audit.height} pixels (max ${SIDE_CAP}x${SIDE_CAP})`,
    );
  }
  if (audit.width < 1 || audit.height < 1) {
    audit.problems.push("picture: image has no pixels");
  }
  const done = audit;
  return done;
}

function grouped(n: number): string {
  const text = n.toLocaleString("en-US");
  return text;
}

function runEntry(): void {
  const here = fileURLToPath(new URL(".", import.meta.url));
  const source = join(here, "entry.png");
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  const target = join(outDir, "entry.png");
  mkdirSync(outDir, { recursive: true });
  copyFileSync(source, target);
  const shipped = readFileSync(source);
  const delivered = readFileSync(target);
  const size = statSync(target).size;
  const audit = auditPng(delivered);
  const problems = [...audit.problems];
  if (size !== shipped.length || size !== delivered.length) {
    problems.push("picture: copied size does not match the shipped file");
  }
  if (size > BYTE_CAP) {
    problems.push(
      `picture cap: entry.png is ${grouped(size)} bytes (max ${grouped(BYTE_CAP)})`,
    );
  }
  const summary =
    `copied entry.png (${grouped(size)} bytes, ${audit.width}x${audit.height} pixels, ${audit.chunks} chunks)`;
  console.error(summary);
  if (problems.length > 0) {
    for (const line of problems) {
      console.error(`main.ts: ${line}`);
    }
    process.exit(1);
  }
}

runEntry();
