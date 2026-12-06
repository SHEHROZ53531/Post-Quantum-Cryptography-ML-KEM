// build a simple table from headers and rows
function makeTable(headers, rows) {
    const table = document.createElement("table");
    const head = table.insertRow();
    headers.forEach(function (h) {
        const th = document.createElement("th");
        th.textContent = h;
        head.appendChild(th);
    });
    rows.forEach(function (row) {
        const tr = table.insertRow();
        row.forEach(function (cell) {
            tr.insertCell().textContent = cell;
        });
    });
    return table;
}

// send message to the server and show the encrypted result
async function encryptMessage() {
    const text = document.getElementById("message").value;
    const noise = document.getElementById("noise").value;

    const response = await fetch("/encrypt", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: text, noise: noise })
    });
    const data = await response.json();

    if (!response.ok) {
        document.getElementById("steps").textContent = data.error;
        return;
    }

    document.getElementById("steps").textContent =
        "Original message : " + data.original_bytes + " bytes\n" +
        "Message as bits  : " + data.bit_count + " bits (first 16: " + data.first_bits.join("") + ")\n" +
        "Public key matrix: " + data.matrix_shape + "\n" +
        "Noise bound      : " + data.noise + "\n" +
        "Ciphertext pairs : " + data.pair_count + " (one per bit)\n" +
        "Ciphertext size  : " + data.cipher_bytes + " bytes (" + data.expansion + "x bigger)";

    // put ciphertext in the box so it can be decrypted (or edited first)
    document.getElementById("cipher").value = JSON.stringify(data.cipher);
    document.getElementById("result").textContent = "Nothing yet...";
    document.getElementById("perbit").innerHTML = "";
}

// send ciphertext to the server and show the decrypted result
async function decryptMessage() {
    const cipherText = document.getElementById("cipher").value;
    let cipher;
    try {
        cipher = JSON.parse(cipherText);
    } catch (error) {
        document.getElementById("result").textContent = "Ciphertext is not valid. Encrypt first.";
        return;
    }

    const response = await fetch("/decrypt", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ cipher: cipher })
    });
    const data = await response.json();

    if (!response.ok) {
        document.getElementById("result").textContent = data.error;
        return;
    }

    let report = "Decrypted message: " + data.text + "\n";
    if (data.wrong_bits !== null) {
        report += "Wrong bits       : " + data.wrong_bits + " out of " + data.bit_count;
    }
    document.getElementById("result").textContent = report;

    // table with the first 8 bits
    const rows = data.details.map(function (item) {
        const status = item.original === item.decoded ? "OK" : "WRONG";
        return [item.index, item.original, item.d, item.decoded, status];
    });
    const box = document.getElementById("perbit");
    box.innerHTML = "";
    box.appendChild(makeTable(["Bit no.", "Original bit", "Leftover d", "Decoded bit", "Result"], rows));
}

// run the noise experiment and show graph + table
async function showNoiseGraph() {
    const status = document.getElementById("graph-status");
    status.textContent = " Running... please wait";

    const response = await fetch("/noise-graph");
    const data = await response.json();

    document.getElementById("graph-img").src = "data:image/png;base64," + data.image;
    status.textContent = "";

    const rows = data.bounds.map(function (b, i) {
        return [b, data.rates[i] + "%"];
    });
    const box = document.getElementById("graph-table");
    box.innerHTML = "";
    box.appendChild(makeTable(["Noise bound", "Error rate"], rows));
}

// measure LWE vs RSA and show a table
async function showComparison() {
    const status = document.getElementById("compare-status");
    status.textContent = " Measuring... please wait";

    const response = await fetch("/compare");
    const data = await response.json();
    status.textContent = "";

    const box = document.getElementById("compare-table");
    box.innerHTML = "";
    box.appendChild(makeTable(["", "Toy LWE", "RSA-2048"], data.rows));

    document.getElementById("compare-note").textContent =
        "Message: '" + data.message + "' (" + data.message_bytes + " bytes). " +
        "LWE ciphertext is " + data.expansion + "x bigger than the message.";
}