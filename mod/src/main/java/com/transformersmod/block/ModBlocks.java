package com.transformersmod.block;

import com.transformersmod.TransformersMod;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.valueproviders.UniformInt;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DropExperienceBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.function.Supplier;

/** Blocos do mod. Item associado é registrado em ModItems. */
public class ModBlocks {
    public static final DeferredRegister<Block> BLOCKS =
            DeferredRegister.create(Registries.BLOCK, TransformersMod.MODID);

    public static final DeferredBlock<Block> ENERGON_ORE = registerBlock("energon_ore",
            () -> new DropExperienceBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.STONE).strength(3.0f, 3.0f)
                    .requiresCorrectToolForDrops().sound(SoundType.STONE), UniformInt.of(3, 7)));
    public static final DeferredBlock<Block> DEEPSLATE_ENERGON_ORE = registerBlock("deepslate_energon_ore",
            () -> new DropExperienceBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.DEEPSLATE).strength(4.5f, 3.0f)
                    .requiresCorrectToolForDrops().sound(SoundType.DEEPSLATE), UniformInt.of(5, 9)));
    public static final DeferredBlock<Block> ENERGON_BLOCK = registerBlock("energon_block",
            () -> new Block(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.COLOR_BLUE).strength(4.0f, 6.0f)
                    .requiresCorrectToolForDrops().sound(SoundType.METAL)
                    .lightLevel(state -> 14)));
    public static final DeferredBlock<Block> CYBERTRON_METAL = registerBlock("cybertron_metal",
            () -> new Block(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.METAL).strength(5.0f, 8.0f)
                    .requiresCorrectToolForDrops().sound(SoundType.METAL)));
    public static final DeferredBlock<Block> CYBERTRON_GROUND = registerBlock("cybertron_ground",
            () -> new Block(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.STONE).strength(2.0f, 2.0f)
                    .requiresCorrectToolForDrops().sound(SoundType.STONE)));
    public static final DeferredBlock<Block> ALLSPARK_BLOCK = registerBlock("allspark_block",
            () -> new Block(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.COLOR_LIGHT_BLUE).strength(6.0f, 10.0f)
                    .requiresCorrectToolForDrops().sound(SoundType.METAL)
                    .lightLevel(state -> 15)));

    private static DeferredBlock<Block> registerBlock(String name, Supplier<Block> block) {
        return BLOCKS.register(name, block);
    }
}
