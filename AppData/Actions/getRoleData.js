module.exports = {
    data: { name: "Get Role Data" },
    category: "Role Data",
    UI: [
        {
            element: "role",
            storeAs: "role"
        },
        "-",
        {
            element: "input",
            name: "Data Name",
            storeAs: "dataName"
        },
        "-",
        {
            element: "input",
            name: "Default Value",
            storeAs: "defaultValue"
        },
        "-",
        {
            element: "store",
            storeAs: "store"
        }
    ],
    subtitle: (values, constants) => {
        return `Role: ${constants.role(values.role)} - Data Name: ${values.dataName} - Store As: ${constants.variable(values.store)}`
    },
    compatibility: ["Any"],
   async run(values, msg, client, bridge) { 
        var storedData = bridge.data.IO.get();
        if (!storedData.roles) {
          storedData.roles = {};
        }
    
        let role = await bridge.getRole(values.role)

        let roleData = '';
        if (values.defaultValue != undefined) {
            roleData = bridge.transf(values.defaultValue)
        }

        try {
            if (storedData.roles[role.id][bridge.transf(values.dataName)]) roleData = storedData.roles[role.id][bridge.transf(values.dataName)];
        } catch (error) {
            storedData.roles[role.id] = {}
            bridge.data.IO.write(storedData)
        }

        bridge.store(values.store, roleData)
    }
}