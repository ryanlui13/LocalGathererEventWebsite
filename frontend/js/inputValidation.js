//Ensure Zip code is string and is 5 digits 
function validateEventZipCode(zipCode) {
    return (typeof zipCode === "string" && /^\d{5}$/.test(zipCode)) ? null : "ZIP code must contain exactly 5 digits.";
}


//Ensure capacity non-empty and within the range of 1 and 100000 ----- return null if tests passes
function validateEventCapacity(value) {
    if (typeof value !== "string" || !value.trim()) {
        return "Capacity must be a whole number from 1 to 100000.";
    }

    //Ensure it does not include fractions and stays within bound
    const capacity = Number(value);
    if (!Number.isSafeInteger(capacity) || capacity < 1 || capacity > 100000) {
        return "Capacity must be a whole number from 1 to 100000.";
    }

    return null;
}

//Functions to be exported for validation testing
const EventInputValidation = { validateEventZipCode, validateEventCapacity };

if (typeof module !== "undefined" && module.exports) {
    module.exports = EventInputValidation;
}

if (typeof window !== "undefined") {
    window.EventInputValidation = EventInputValidation;
}