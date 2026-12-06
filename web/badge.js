"use strict";
const badge = document.querySelector('a[href$=".svg"]').href;
const page = new URL("./", document.baseURI).href;
document.querySelector("#embed").value = `[![Replication deposits](${badge})](${page})`;
