// The test files should be named with the .test.js extension and placed in the same directory as the files they are testing. For example, if you have a file named sum.js, you should create a test file named sum.test.js in the same directory.

const { sum_test, arrayLengthTest } = require('../../javascript');

test("sum_test adds two numbers correctly", () => {
    expect(sum_test(2, 3)).toBe(5); //.toBe tests for exact match
});

test("arrayLengthTest returns the correct length of an array", () => {
    expect(arrayLengthTest([1, 2, 3, 4])).toHaveLength(4); //.toHaveLength tests for the length of an array
});
