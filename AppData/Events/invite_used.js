module.exports = {
  name: "Invite Used",
  category: "Invites",
  nameSchemes: ["Store Invited Member As", "Store Invite As"],
  config: {
    maxInvitesToStore: 100
  },
  initialize(client, data, run) {
    const inviteCache = {};
    const MAX_INVITES = data.config?.maxInvitesToStore || 100;
    
    // Cache new invites when they're created
    client.on('inviteCreate', (invite) => {
      if (!inviteCache[invite.guild.id]) {
        inviteCache[invite.guild.id] = {};
      }
      inviteCache[invite.guild.id][invite.code] = invite.uses;
    });
    
    // Listen for member joins and check which invite was used
    client.on('guildMemberAdd', async (member) => {
      try {
        const guild = member.guild;
        
        // Initialize cache for this guild if needed
        if (!inviteCache[guild.id]) {
          inviteCache[guild.id] = {};
        }
        
        // Get current invites
        const invites = await guild.getInvites();
        invites.slice(0, MAX_INVITES).forEach(invite => {
          const previousUses = inviteCache[guild.id][invite.code] ?? 0;
          
          // If use count increased, this is the invite that was used
          if (invite.uses > previousUses) {
            run([member, invite], {
              guild,
            });
          }
          
          // Update cache with latest counts
          inviteCache[guild.id][invite.code] = invite.uses;
        });
      } catch (err) {
        console.error('Error checking invite for member:', err);
      }
    });
  }
};
