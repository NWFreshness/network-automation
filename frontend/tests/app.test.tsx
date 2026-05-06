import { render, screen } from "@testing-library/react";
import "@testing-library/jest-dom";
import { App } from "../src/App";

const storage: Record<string, string> = {};

beforeAll(() => {
  Object.defineProperty(window, "localStorage", {
    value: {
      getItem: (key: string) => storage[key] || null,
      setItem: (key: string, value: string) => { storage[key] = value; },
      removeItem: (key: string) => { delete storage[key]; },
      clear: () => { Object.keys(storage).forEach((k) => delete storage[k]); },
    },
    writable: true,
  });
});

beforeEach(() => {
  Object.keys(storage).forEach((k) => delete storage[k]);
});

test("renders login screen when no token exists", () => {
  render(<App />);
  expect(screen.getByText("Network Automation")).toBeInTheDocument();
  expect(screen.getByPlaceholderText("Username")).toBeInTheDocument();
});
