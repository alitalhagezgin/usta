const assert = require("assert");
const utils = require("../utils");

assert.strictEqual(utils.formatDate(new Date(2024, 0, 5)), "2024-1-5");
assert.strictEqual(utils.validateEmail("a@b.com"), true);

console.log("all tests passed");
