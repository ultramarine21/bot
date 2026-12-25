module.exports = {
  data: {
    name: "Remove Formatting",
  },
  aliases: ["strip formatting", "unbold", "underline remove", "remove underline", "remove italics", "unitalicize", "remove strikethrough", "unstrike", "remove codeblock", "strip codeblock", "remove inline code", "strip inline code", "remove spoiler", "unspoiler", "remove all formatting", "strip all formatting"],
  category: "Text",
  UI: [
    {
      element: "largeInput",
      name: "Input Text",
      storeAs: "input"
    },
    "-",
    {
      element: "store",
      storeAs: "store",
      name: "Store Cleaned Text As"
    }
  ],

  subtitle: (data) => {
    return `Remove formatting from "${data.input}"`
  },
  
  async run(values, message, client, bridge) {
    let input = bridge.transf(values.input);
    let replace = bridge.transf(values.replace);
    let charactersToRemove = [
      /\*\*(.*?)\*\*/gs, // Bold
      /__(.*?)__/gs,     // Underline
      /\*(.*?)\*/gs,     // Italics
      /~~(.*?)~~/gs,     // Strikethrough
      /```(.*?)```/gs,   // Codeblock
      /`(.*?)`/gs,       // Inline Code
      /\|\|(.*?)\|\|/gs  // Spoiler
    ];

    let output = input;

    for (const charPattern of charactersToRemove) {
      output = output.replace(charPattern, '$1');
    }

    bridge.store(values.store, output)
  },
};