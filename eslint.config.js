const nodeGlobals = {
  require: "readonly",
  module: "writable",
  exports: "writable",
  __dirname: "readonly",
  process: "readonly",
  console: "readonly"
};

const browserGlobals = {
  window: "readonly",
  document: "readonly",
  console: "readonly",
  fetch: "readonly",
  localStorage: "readonly",
  alert: "readonly"
};

const jestGlobals = {
  test: "readonly",
  it: "readonly",
  describe: "readonly",
  expect: "readonly",
  beforeEach: "readonly",
  afterEach: "readonly",
  beforeAll: "readonly",
  afterAll: "readonly",
  jest: "readonly"
};

module.exports = [
  {
    files: ["**/*.js"],
    languageOptions: {
      ecmaVersion: 2022,
      sourceType: "script",
      globals: { ...browserGlobals, ...nodeGlobals }
    }
  },
  {
    files: ["**/*.test.js"],
    languageOptions: {
      globals: { ...browserGlobals, ...nodeGlobals, ...jestGlobals }
    }
  },
  { ignores: ["node_modules/**"] }
];