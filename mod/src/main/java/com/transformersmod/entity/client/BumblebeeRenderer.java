package com.transformersmod.entity.client;

import com.transformersmod.TransformersMod;
import com.transformersmod.entity.BumblebeeEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.DefaultedEntityGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

/** Renderer GeckoLib 4.7.x — caminhos padrão geo/entity/bumblebee.geo.json etc. */
public class BumblebeeRenderer extends GeoEntityRenderer<BumblebeeEntity> {
    public BumblebeeRenderer(EntityRendererProvider.Context context) {
        super(context, new DefaultedEntityGeoModel<>(ResourceLocation.fromNamespaceAndPath(
                TransformersMod.MODID, "bumblebee")));
    }
}
