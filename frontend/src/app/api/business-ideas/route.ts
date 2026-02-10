import { NextRequest, NextResponse } from 'next/server';
import { getDatabase } from '@/lib/db';
import type { Problem } from '@/lib/types';

const JSON_FIELDS = [
  'tags',
  'evidence_snippets',
  'willingness_to_pay',
  'tech_stack',
  'ai_tools',
  'source_urls',
] as const;

function safeJsonParse(value: unknown): string[] {
  if (Array.isArray(value)) return value;
  if (typeof value !== 'string') return [];
  try {
    const parsed = JSON.parse(value);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function deserializeRow(row: Record<string, unknown>): Problem {
  const result = { ...row } as Record<string, unknown>;

  for (const field of JSON_FIELDS) {
    if (field in result) {
      result[field] = safeJsonParse(result[field]);
    }
  }

  if ('no_code_feasible' in result) {
    result.no_code_feasible = Boolean(result.no_code_feasible);
  }

  return result as unknown as Problem;
}

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = request.nextUrl;
    const limitParam = parseInt(searchParams.get('limit') || '100', 10);
    const limit = Math.min(Math.max(1, limitParam), 500);

    const db = getDatabase();
    const rows = db.prepare('SELECT * FROM problems LIMIT ?').all(limit) as Record<string, unknown>[];

    const data: Problem[] = rows.map(deserializeRow);

    return NextResponse.json({ data });
  } catch (error) {
    console.error('Failed to fetch business ideas:', error);
    return NextResponse.json({ data: [] });
  }
}
