import { render, screen } from "@testing-library/react";

import { App } from "./App";
import { app, today } from "./copy";
import { axeViolations } from "./test/a11y";

describe("App shell", () => {
  it("shows the page title and the empty-closet prompt", () => {
    render(<App />);
    expect(screen.getByRole("heading", { level: 1, name: today.title })).toBeInTheDocument();
    expect(screen.getByText(today.empty)).toBeInTheDocument();
  });

  it("has a skip link to the main landmark", () => {
    render(<App />);
    expect(screen.getByRole("link", { name: app.skipToContent })).toHaveAttribute("href", "#main");
    expect(screen.getByRole("main")).toHaveAttribute("id", "main");
  });

  it("has no axe violations", async () => {
    const { container } = render(<App />);
    expect(await axeViolations(container)).toEqual([]);
  });
});
