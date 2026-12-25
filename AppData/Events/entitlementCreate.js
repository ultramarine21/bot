module.exports = {
    name: "Entitlement Created",
    category: "Monetization",

    nameSchemes: ["Store Entitlement As"],
    initialize(client, data, run) {
        client.on("entitlementCreate", (entitlement) => {
            run([
                entitlement,
            ], entitlement);
        });
    },
};