import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";

import { createWorker } from "tesseract.js";

const ROOT_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const DOCS_DIR = path.join(ROOT_DIR, "docs");
const PARSED_DIR = path.join(DOCS_DIR, "parsed");
const QUESTION_PDF = path.join(DOCS_DIR, "CFA L1 付费1000题.pdf");

const SUBJECTS = [
  { title: "财务报表", answerPdf: "财务报表.pdf", subject: "FSA", concept: "Financial Statement Analysis Imported Bank" },
  { title: "公司发行人", answerPdf: "公司金融.pdf", subject: "Corporate Issuers", concept: "Corporate Issuers Imported Bank" },
  { title: "股权投资", answerPdf: "股权投资.pdf", subject: "Equity", concept: "Equity Investments Imported Bank" },
  { title: "固定收益", answerPdf: "固定收益.pdf", subject: "Fixed Income", concept: "Fixed Income Imported Bank" },
  { title: "经济学", answerPdf: "经济学.pdf", subject: "Economics", concept: "Economics Imported Bank" },
  { title: "另类投资", answerPdf: "另类投资.pdf", subject: "Alternative", concept: "Alternative Investments Imported Bank" },
  { title: "数量分析", answerPdf: "数量分析.pdf", subject: "Quant", concept: "Quantitative Methods Imported Bank" },
  { title: "衍生品", answerPdf: "衍生品.pdf", subject: "Derivatives", concept: "Derivatives Imported Bank" },
  { title: "职业道德", answerPdf: "职业道德.pdf", subject: "Ethics", concept: "Ethics Imported Bank" },
  { title: "组合管理", answerPdf: "组合管理.pdf", subject: "Portfolio", concept: "Portfolio Management Imported Bank" },
];

const selectedSubjects = new Set(
  process.argv
    .slice(2)
    .filter((arg) => arg.startsWith("--subject="))
    .map((arg) => arg.split("=")[1]),
);

const QUESTION_PATTERN =
  /(^|\n)\s*(\d+)\.\s*(.*?)\s+A\.\s+(.*?)\s+B\.\s+(.*?)\s+C\.\s+(.*?)(?=\n\s*\d+\.\s*|\Z)/gms;

function normalizeText(text) {
  return text
    .replace(/\u000c/g, "\n")
    .replace(/\r/g, "")
    .replace(/\u00a0/g, " ")
    .replace(/[：]/g, ":")
    .replace(/\s+\n/g, "\n")
    .replace(/\n{3,}/g, "\n\n");
}

function compact(text) {
  return text.replace(/\s+/g, " ").trim();
}

function readCommandOutput(command, args) {
  try {
    return execFileSync(command, args, { encoding: "utf8" });
  } catch (error) {
    if (error?.status === 0 && typeof error.stdout === "string") {
      return error.stdout;
    }
    throw error;
  }
}

function runCommand(command, args) {
  try {
    execFileSync(command, args, { stdio: "pipe" });
  } catch (error) {
    if (error?.status === 0) {
      return;
    }
    throw error;
  }
}

function parseQuestionPdf() {
  const raw = readCommandOutput("pdftotext", [QUESTION_PDF, "-"]);
  const text = normalizeText(raw);
  const parsed = [];

  for (let i = 0; i < SUBJECTS.length; i += 1) {
    const current = SUBJECTS[i];
    const next = SUBJECTS[i + 1];
    const start = text.split(current.title, 2)[1];
    if (!start) continue;
    const block = normalizeText(next ? start.split(next.title, 2)[0] : start).replace(/^\s*\d+\s*$/gm, "");

    for (const match of block.matchAll(QUESTION_PATTERN)) {
      parsed.push({
        source_subject: current.title,
        source_number: Number(match[2]),
        subject: current.subject,
        concept: current.concept,
        difficulty: "Medium",
        content: compact(match[3]),
        options: {
          A: compact(match[4]),
          B: compact(match[5]),
          C: compact(match[6]),
        },
      });
    }
  }

  return parsed;
}

function parseCorrectAnswer(text) {
  const match = text.match(/\b([ABC])\.\s*Correct\b/i);
  return match ? match[1].toUpperCase() : null;
}

async function parseAnswerPdf(config, expectedCount) {
  const worker = await createWorker("eng");
  const pdfPath = path.join(DOCS_DIR, config.answerPdf);
  const pagesOutput = new Map();
  const tempDir = fs.mkdtempSync(path.join(os.tmpdir(), `cfa-${config.subject.toLowerCase()}-`));
  const pdfInfo = readCommandOutput("pdfinfo", [pdfPath]);
  const pageCount = Number((pdfInfo.match(/Pages:\s+(\d+)/) || [])[1] || 0);

  try {
    for (let page = 1; page <= pageCount; page += 1) {
      if (page === 1 || page % 10 === 0) {
        console.log(`  OCR page ${page}/${pageCount} for ${config.subject}...`);
      }
      const prefix = path.join(tempDir, `page-${String(page).padStart(3, "0")}`);
      runCommand("pdftoppm", ["-f", String(page), "-l", String(page), "-png", pdfPath, prefix]);
      const generated = fs
        .readdirSync(tempDir)
        .filter((name) => name.startsWith(path.basename(prefix)) && name.endsWith(".png"))
        .sort();
      const imagePath = generated[0] ? path.join(tempDir, generated[0]) : "";
      if (!imagePath) {
        continue;
      }
      const { data } = await worker.recognize(imagePath);
      const text = normalizeText(data.text);
      const answer = parseCorrectAnswer(text);
      const numberMatch = text.match(/Solution\s*-\s*(\d+)\s*-/i);
      const solutionNumber = Number(numberMatch?.[1] || 0);

      if (solutionNumber && answer && !pagesOutput.has(solutionNumber)) {
        pagesOutput.set(solutionNumber, {
          answer,
          solution_page: page,
          solution_number: solutionNumber,
          preview: compact(text).slice(0, 320),
        });
      }

      if (pagesOutput.size >= expectedCount) {
        break;
      }
    }
  } finally {
    await worker.terminate();
    fs.rmSync(tempDir, { recursive: true, force: true });
  }

  return pagesOutput;
}

async function main() {
  fs.mkdirSync(PARSED_DIR, { recursive: true });
  const questions = parseQuestionPdf();
  const grouped = new Map();

  for (const question of questions) {
    const list = grouped.get(question.subject) || [];
    list.push(question);
    grouped.set(question.subject, list);
  }

  const combinedBySubject = new Map();

  for (const file of fs.readdirSync(PARSED_DIR).filter((name) => name.endsWith("_questions.json"))) {
    const existing = JSON.parse(fs.readFileSync(path.join(PARSED_DIR, file), "utf8"));
    if (existing.length) {
      combinedBySubject.set(existing[0].subject, existing);
    }
  }

  for (const config of SUBJECTS) {
    if (selectedSubjects.size && !selectedSubjects.has(config.subject)) {
      continue;
    }
    const subjectQuestions = grouped.get(config.subject) || [];
    if (!subjectQuestions.length) continue;

    console.log(`Parsing answers for ${config.subject} (${subjectQuestions.length} questions)...`);
    const answers = await parseAnswerPdf(config, subjectQuestions.length);

    const enriched = subjectQuestions
      .map((question) => {
        const answerInfo = answers.get(question.source_number);
        if (!answerInfo) return null;
        return {
          ...question,
          answer: answerInfo.answer,
          source_solution_page: answerInfo.solution_page,
          source_solution_number: answerInfo.solution_number,
          solution_preview: answerInfo.preview,
        };
      })
      .filter(Boolean);

    combinedBySubject.set(config.subject, enriched);
    fs.writeFileSync(
      path.join(PARSED_DIR, `${config.subject.toLowerCase()}_questions.json`),
      JSON.stringify(enriched, null, 2),
      "utf8",
    );
    console.log(`Saved ${enriched.length} questions for ${config.subject}.`);
  }

  const combined = [...combinedBySubject.values()].flat().sort((a, b) => {
    if (a.subject !== b.subject) {
      return a.subject.localeCompare(b.subject);
    }
    return a.source_number - b.source_number;
  });

  fs.writeFileSync(
    path.join(PARSED_DIR, "cfa_question_bank.json"),
    JSON.stringify(combined, null, 2),
    "utf8",
  );
  console.log(`Done. Total imported records: ${combined.length}`);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
