package com.transformersmod;

import com.transformersmod.block.ModBlocks;
import com.transformersmod.entity.ModEntities;
import com.transformersmod.entity.client.ProtoformRenderer;
import com.transformersmod.entity.client.SideswipeRenderer;
import com.transformersmod.entity.client.IonBoltRenderer;
import com.transformersmod.item.ModItems;
import net.minecraft.world.entity.EntityType;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.Mod;
import net.neoforged.fml.common.Mod.EventBusSubscriber;
import net.neoforged.fml.common.Mod.EventBusSubscriber.Bus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.eventbus.api.SubscribeEvent;
import software.bernie.geckolib.GeckoLib;

@Mod(TransformersMod.MODID)
public class TransformersMod {
    public static final String MODID = "transformersmod";

    public TransformersMod(IEventBus modEventBus) {
        GeckoLib.initialize();
        ModBlocks.BLOCKS.register(modEventBus);
        ModItems.ITEMS.register(modEventBus);
        ModItems.CREATIVE_TABS.register(modEventBus);
        ModEntities.ENTITIES.register(modEventBus);
        modEventBus.addListener(ModEntities::registerAttributes);
    }

    @EventBusSubscriber(modid = MODID, bus = Bus.MOD, value = Dist.CLIENT)
    public static class ClientModEvents {
        @SubscribeEvent
        public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
            event.registerEntityRenderer(ModEntities.SIDESWIPE.get(), SideswipeRenderer::new);
            event.registerEntityRenderer(ModEntities.PROTOFORM.get(), ProtoformRenderer::new);
            event.registerEntityRenderer(ModEntities.ION_BOLT.get(), IonBoltRenderer::new);
        }
    }
}
