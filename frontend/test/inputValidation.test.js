//import functions from inputValidation.js
const {
    validateEventZipCode,
    validateEventCapacity
} = require("../js/inputValidation");


test("event ZIP code accepts exactly five digits", () => {
    expect(validateEventZipCode("10001")).toBeNull();
    expect(validateEventZipCode("1001A")).toBe("ZIP code must contain exactly 5 digits.");
});

test("event capacity accepts positive whole numbers within the service range", () => {
    expect(validateEventCapacity("25")).toBeNull();
    expect(validateEventCapacity("100000")).toBeNull();
    expect(validateEventCapacity("0")).toBe("Capacity must be a whole number from 1 to 100000.");
    expect(validateEventCapacity("2.5")).toBe("Capacity must be a whole number from 1 to 100000.");
    expect(validateEventCapacity("100001")).toBe("Capacity must be a whole number from 1 to 100000.");
    expect(validateEventCapacity("")).toBe("Capacity must be a whole number from 1 to 100000.");
});
