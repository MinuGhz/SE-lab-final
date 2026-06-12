import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { FaDocker, FaNpm } from "react-icons/fa";
import { FaPython } from "react-icons/fa6";
import { SiDebian, SiUbuntu } from "react-icons/si";

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const outDir = join(root, "static", "monitor", "icons");
mkdirSync(outDir, { recursive: true });

const icons = {
  "python.svg": React.createElement(FaPython, { color: "#3776ab", size: 256 }),
  "npm.svg": React.createElement(FaNpm, { color: "#cb3837", size: 256 }),
  "debian.svg": React.createElement(SiDebian, { color: "#a80030", size: 256 }),
  "ubuntu.svg": React.createElement(SiUbuntu, { color: "#e95420", size: 256 }),
  "docker.svg": React.createElement(FaDocker, { color: "#2496ed", size: 256 }),
};

for (const [name, element] of Object.entries(icons)) {
  writeFileSync(join(outDir, name), renderToStaticMarkup(element));
}
