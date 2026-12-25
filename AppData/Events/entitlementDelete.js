module.exports = {
    name: "Entitlement Deleted",
    category: "Monetization",
    nameSchemes: ["Store Entitlement As"],
    initialize(client, data, run) {
        client.on("entitlementDelete", (entitlement) => {
            run([
                entitlement,
            ], entitlement);
        });
    },
};