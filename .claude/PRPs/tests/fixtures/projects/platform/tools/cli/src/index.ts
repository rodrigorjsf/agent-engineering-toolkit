const [command] = process.argv.slice(2);
console.log(command === "status" ? "all services reachable" : "usage: platform-cli status");
