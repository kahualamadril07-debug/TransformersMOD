package com.transformersmod.world;

import com.transformersmod.TransformersMod;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.Level;

/** Chaves das dimensões do mod (dados em data/transformersmod/dimension/). */
public class ModDimensions {
    public static final ResourceKey<Level> CYBERTRON = ResourceKey.create(Registries.DIMENSION,
            ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "cybertron"));
}
