function add(a, b) {
    return a + b;
}

function checkString(str) {
    return typeof str === 'string' && str.length > 0;
}

function runTests() {
    console.log('Starting tests...');
    
    const results = [];
    
    // Test 1: Addition
    try {
        const sum = add(2, 3);
        if (sum === 5) {
            results.push('✓ Test 1 passed: add(2, 3) === 5');
            console.log('Test 1 passed');
        } else {
            results.push('✗ Test 1 failed: add(2, 3) !== 5');
            console.error('Test 1 failed');
        }
    } catch (error) {
        results.push(`✗ Test 1 error: ${error.message}`);
        console.error('Test 1 error:', error);
    }
    
    // Test 2: String check
    try {
        const isValid = checkString('hello');
        if (isValid) {
            results.push('✓ Test 2 passed: checkString("hello") is true');
            console.log('Test 2 passed');
        } else {
            results.push('✗ Test 2 failed: checkString("hello") is false');
            console.error('Test 2 failed');
        }
        
        const isInvalid = checkString(123);
        if (!isInvalid) {
            results.push('✓ Test 2b passed: checkString(123) is false');
            console.log('Test 2b passed');
        } else {
            results.push('✗ Test 2b failed: checkString(123) is true');
            console.error('Test 2b failed');
        }
    } catch (error) {
        results.push(`✗ Test 2 error: ${error.message}`);
        console.error('Test 2 error:', error);
    }
    
    document.getElementById('testResults').textContent = results.join('\n');
    console.log('Tests completed.');
}

document.getElementById('runTests').addEventListener('click', runTests);