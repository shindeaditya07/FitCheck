import axe from "axe-core";

/**
 * Run axe-core on the rendered DOM and return the violations as readable lines.
 * jsdom has no layout, so this covers DOM-level rules (names, roles, labels, landmarks).
 * Colour contrast and the 375 px layout are checked by hand in the browser (build plan 1.7).
 */
export async function axeViolations(container: Element): Promise<string[]> {
  const result = await axe.run(container, { rules: { "color-contrast": { enabled: false } } });
  return result.violations.map((v) => `${v.id}: ${v.help} (${String(v.nodes.length)} node(s))`);
}
