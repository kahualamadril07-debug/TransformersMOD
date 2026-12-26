package com.transformersmod.item;

import com.transformersmod.world.ModDimensions;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Estabilizador Dimensional: teleporta entre o mundo normal e Cybertron. */
public class DimensionStabilizerItem extends Item {
    public DimensionStabilizerItem(Properties properties) { super(properties); }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (level.isClientSide()) return InteractionResultHolder.success(stack);
        player.getCooldowns().addCooldown(this, 60);
        if (player instanceof ServerPlayer serverPlayer) {
            var server = serverPlayer.server;
            boolean toCybertron = serverPlayer.level().dimension() != ModDimensions.CYBERTRON;
            var targetLevel = server.getLevel(toCybertron ? ModDimensions.CYBERTRON : Level.OVERWORLD);
            if (targetLevel == null) {
                player.displayClientMessage(Component.translatable("message.transformersmod.dimension_missing"), true);
                return InteractionResultHolder.fail(stack);
            }
            Vec3PosSafe pos = findSafePos(targetLevel, serverPlayer);
            serverPlayer.teleportTo(targetLevel, pos.x, pos.y, pos.z,
                    serverPlayer.getYRot(), serverPlayer.getXRot());
            level.playSound(null, player.getX(), player.getY(), player.getZ(),
                    SoundEvents.ENDERMAN_TELEPORT, SoundSource.PLAYERS, 1.2f, 0.7f);
            player.displayClientMessage(Component.translatable(
                    toCybertron ? "message.transformersmod.to_cybertron" : "message.transformersmod.to_overworld"), true);
        }
        return InteractionResultHolder.consume(stack);
    }

    private record Vec3PosSafe(double x, double y, double z) {}

    private Vec3PosSafe findSafePos(ServerLevel level, ServerPlayer player) {
        BlockPos origin = new BlockPos(
                (int) player.getX(), Math.max(level.getMinBuildHeight() + 2, 70), (int) player.getZ());
        for (int y = origin.getY(); y < level.getMaxBuildHeight() - 2; y++) {
            var pos = origin.above(y - origin.getY());
            if (level.getBlockState(pos).isAir() && level.getBlockState(pos.above()).isAir()
                    && !level.getBlockState(pos.below()).getCollisionShape(level, pos).isEmpty()) {
                return new Vec3PosSafe(pos.getX() + 0.5, pos.getY() + 1, pos.getZ() + 0.5);
            }
        }
        return new Vec3PosSafe(player.getX(), 72, player.getZ());
    }
}
