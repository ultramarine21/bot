module.exports = {
    name: "Entitlement Updated",
    category: "Monetization",
    nameSchemes: ["Store Entitlement As", "Store Old Entitlement As (JSON)"],
    initialize(client, data, run) {
        client.on("entitlementUpdate", (entitlement, oldEntitlement) => {
            run([
                entitlement,
                oldEntitlement,
            ], entitlement, oldEntitlement);
        });
    },
};
